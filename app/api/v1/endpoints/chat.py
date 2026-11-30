from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.database import get_db
from app.models.user import User
from app.models.chat import ChatChannel, ChatMessage, ChatType, MessageType
from app.models.contract import DigitalContract
from app.models.project import Project, ProjectRole
from app.models.invitation import Invitation, InvitationStatus
from app.dependencies import get_current_user

router = APIRouter(prefix="/chat", tags=["Muloqot va Xabarlar (Chat & Messaging)"])


# --- Sxemalar ---

class SendMessageRequest(BaseModel):
    content: str = Field(..., example="Assalomu alaykum! EduPay bo'yicha arizangizni ko'rib chiqdim.")
    message_type: MessageType = MessageType.TEXT
    file_name: Optional[str] = None
    file_size_kb: Optional[float] = None
    file_url: Optional[str] = None
    contract_id: Optional[int] = None
    deadline_text: Optional[str] = None


class MessageResponse(BaseModel):
    id: int
    channel_id: int
    sender_id: Optional[int] = None
    sender_name: Optional[str] = None
    sender_role: Optional[str] = None
    content: str
    message_type: MessageType
    file_name: Optional[str] = None
    file_size_kb: Optional[float] = None
    file_url: Optional[str] = None
    contract_id: Optional[int] = None
    is_ai_bot: bool
    deadline_text: Optional[str] = None
    is_read: bool
    created_at: datetime


class ChannelListItemResponse(BaseModel):
    id: int
    title: str
    chat_type: ChatType
    last_message: Optional[str] = None
    unread_count: int = 0
    role_title: Optional[str] = None
    avatar_url: Optional[str] = None
    video_room_url: Optional[str] = None
    updated_at: datetime


class CreateDirectChatRequest(BaseModel):
    recipient_id: int
    project_id: Optional[int] = None
    initial_message: Optional[str] = None


# --- Marshrutlar ---

@router.get(
    "/channels",
    response_model=List[ChannelListItemResponse],
    summary="Muloqot xonalari ro'yxati (Jamoa va Takliflar tablari)"
)
def list_my_chat_channels(
    tab: str = Query("Jamoa", description="'Jamoa' (guruh va jamoa chatlari) yoki 'Takliflar' (shaxsiy takliflar)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Muloqot oynasi:**
    - `Jamoa` tabi: EduPay guruhi, Aziz Eshmatov (Dasturchi), Aziz Eshmatov (Dizayner)
    - `Takliflar` tabi: CoinPay, StartGoal, MarketPlay, EduCenter
    """
    # Foydalanuvchiga tegishli loyihalar (asoschi, tayinlangan mutaxassis yoki qabul qilingan a'zo)
    user_project_ids = [p[0] for p in db.query(Project.id).filter(Project.founder_id == current_user.id).all()]
    assigned_proj_ids = [p[0] for p in db.query(ProjectRole.project_id).filter(ProjectRole.assigned_specialist_id == current_user.id).all()]
    invited_proj_ids = [p[0] for p in db.query(Invitation.project_id).filter(
        (Invitation.sender_id == current_user.id) | (Invitation.recipient_id == current_user.id),
        Invitation.status == InvitationStatus.ACCEPTED
    ).all()]
    all_my_project_ids = list(set(user_project_ids + assigned_proj_ids + invited_proj_ids))

    if tab.lower() == "jamoa":
        conditions = []
        if all_my_project_ids:
            conditions.append(
                and_(
                    ChatChannel.chat_type == ChatType.GROUP,
                    ChatChannel.project_id.in_(all_my_project_ids)
                )
            )
            conditions.append(
                and_(
                    ChatChannel.chat_type == ChatType.DIRECT,
                    ChatChannel.project_id.in_(all_my_project_ids),
                    or_(
                        ChatChannel.user1_id == current_user.id,
                        ChatChannel.user2_id == current_user.id
                    )
                )
            )

        if conditions:
            channels = db.query(ChatChannel).filter(or_(*conditions)).order_by(ChatChannel.updated_at.desc()).all()
        else:
            channels = []
    else:
        channels = db.query(ChatChannel).filter(
            ChatChannel.chat_type == ChatType.DIRECT,
            or_(
                ChatChannel.user1_id == current_user.id,
                ChatChannel.user2_id == current_user.id
            )
        ).order_by(ChatChannel.updated_at.desc()).all()

    results = []
    for ch in channels:
        last_msg = ch.messages[-1].content if ch.messages else "Xabarlar yo'q"
        unread = sum(1 for m in ch.messages if not m.is_read and m.sender_id != current_user.id)

        # Boshqa foydalanuvchini aniqlash
        other_user = None
        if ch.user1_id == current_user.id and ch.user2_id:
            other_user = db.query(User).filter(User.id == ch.user2_id).first()
        elif ch.user2_id == current_user.id and ch.user1_id:
            other_user = db.query(User).filter(User.id == ch.user1_id).first()

        role_title = "CEO" if (other_user and other_user.role == "FOUNDER") else (
            other_user.specialist_profile.title_role if (other_user and other_user.specialist_profile) else None
        )

        title = ch.title or (other_user.full_name if other_user else "Muloqot")

        results.append(ChannelListItemResponse(
            id=ch.id,
            title=title,
            chat_type=ch.chat_type,
            last_message=last_msg,
            unread_count=unread,
            role_title=role_title,
            avatar_url=other_user.avatar_url if other_user else None,
            video_room_url=ch.video_room_url,
            updated_at=ch.updated_at
        ))

    return results


@router.get(
    "/channels/{channel_id}/messages",
    response_model=List[MessageResponse],
    summary="Chat xabarlari tarixi (AI Bot, Fayllar va Shartnoma kartochkalari bilan)"
)
def get_channel_messages(
    channel_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    channel = db.query(ChatChannel).filter(ChatChannel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat topilmadi.")

    messages = db.query(ChatMessage).filter(ChatMessage.channel_id == channel_id).order_by(ChatMessage.created_at.asc()).all()
    
    # Xabarlarni o'qilgan deb belgilash
    for m in messages:
        if m.sender_id != current_user.id:
            m.is_read = True
    db.commit()

    results = []
    for m in messages:
        sender_name = "AI Assistant" if m.is_ai_bot else (m.sender.full_name if m.sender else "Tizim")
        sender_role = "Bot" if m.is_ai_bot else ("CEO" if (m.sender and m.sender.role == "FOUNDER") else "Developer")
        results.append(MessageResponse(
            id=m.id,
            channel_id=m.channel_id,
            sender_id=m.sender_id,
            sender_name=sender_name,
            sender_role=sender_role,
            content=m.content,
            message_type=m.message_type,
            file_name=m.file_name,
            file_size_kb=m.file_size_kb,
            file_url=m.file_url,
            contract_id=m.contract_id,
            is_ai_bot=m.is_ai_bot,
            deadline_text=m.deadline_text,
            is_read=m.is_read,
            created_at=m.created_at
        ))
    return results


@router.post(
    "/channels/{channel_id}/messages",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Chatga xabar yuborish (Matn, Portfolio.pdf fayli yoki Shartnoma)"
)
def send_chat_message(
    channel_id: int,
    req: SendMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    channel = db.query(ChatChannel).filter(ChatChannel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat topilmadi.")

    msg = ChatMessage(
        channel_id=channel_id,
        sender_id=current_user.id,
        content=req.content,
        message_type=req.message_type,
        file_name=req.file_name,
        file_size_kb=req.file_size_kb,
        file_url=req.file_url,
        contract_id=req.contract_id,
        deadline_text=req.deadline_text,
        is_ai_bot=False
    )
    db.add(msg)
    channel.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(msg)

    sender_role = "CEO" if current_user.role == "FOUNDER" else "Developer"
    return MessageResponse(
        id=msg.id,
        channel_id=msg.channel_id,
        sender_id=msg.sender_id,
        sender_name=current_user.full_name,
        sender_role=sender_role,
        content=msg.content,
        message_type=msg.message_type,
        file_name=msg.file_name,
        file_size_kb=msg.file_size_kb,
        file_url=msg.file_url,
        contract_id=msg.contract_id,
        is_ai_bot=False,
        deadline_text=msg.deadline_text,
        is_read=False,
        created_at=msg.created_at
    )


@router.post(
    "/direct",
    response_model=ChannelListItemResponse,
    summary="Foydalanuvchi bilan shaxsiy muloqotni boshlash"
)
def start_direct_chat(
    req: CreateDirectChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Mavjud chatni qidirish
    existing = db.query(ChatChannel).filter(
        ChatChannel.chat_type == ChatType.DIRECT,
        or_(
            (ChatChannel.user1_id == current_user.id) & (ChatChannel.user2_id == req.recipient_id),
            (ChatChannel.user1_id == req.recipient_id) & (ChatChannel.user2_id == current_user.id),
        )
    ).first()

    recipient = db.query(User).filter(User.id == req.recipient_id).first()
    if not recipient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Qabul qiluvchi topilmadi.")

    if not existing:
        existing = ChatChannel(
            title=recipient.full_name,
            chat_type=ChatType.DIRECT,
            project_id=req.project_id,
            user1_id=current_user.id,
            user2_id=req.recipient_id,
            video_room_url=f"https://meet.devstart.uz/room-{current_user.id}-{req.recipient_id}"
        )
        db.add(existing)
        db.commit()
        db.refresh(existing)

    if req.initial_message:
        first_msg = ChatMessage(
            channel_id=existing.id,
            sender_id=current_user.id,
            content=req.initial_message,
            message_type=MessageType.TEXT
        )
        db.add(first_msg)
        existing.updated_at = datetime.utcnow()
        db.commit()

    return ChannelListItemResponse(
        id=existing.id,
        title=recipient.full_name,
        chat_type=existing.chat_type,
        last_message=req.initial_message or "Yangi muloqot boshlandi",
        unread_count=0,
        role_title=recipient.specialist_profile.title_role if recipient.specialist_profile else "Mutaxassis",
        avatar_url=recipient.avatar_url,
        video_room_url=existing.video_room_url,
        updated_at=existing.updated_at
    )


@router.post(
    "/channels/{channel_id}/video-room",
    summary="Videochat xonasi havolasini generatsiya qilish ('📹 Videochat')"
)
def generate_video_room(
    channel_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    channel = db.query(ChatChannel).filter(ChatChannel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat topilmadi.")

    room_url = f"https://meet.devstart.uz/room-{channel.id}"
    channel.video_room_url = room_url
    
    # Guruhga xabar qoldirish
    sys_msg = ChatMessage(
        channel_id=channel.id,
        sender_id=current_user.id,
        content=f"📹 {current_user.full_name} videochat uchrashuvini boshladi: {room_url}",
        message_type=MessageType.TEXT
    )
    db.add(sys_msg)
    db.commit()

    return {"video_room_url": room_url, "message": "Videochat xonasi tayyor."}
