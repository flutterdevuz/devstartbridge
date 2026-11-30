from datetime import datetime
from typing import Any, List, Optional, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.database import get_db
from app.models.user import User
from app.models.support import SupportMessage
from app.dependencies import get_current_user_optional
from app.services.telegram_bot import TelegramBotService, BOT_USERNAME

router = APIRouter(prefix="/support", tags=["Support Bot & Manager Panel"])


# ===================== SCHEMAS =====================
class ReplyMessageRequest(BaseModel):
    text: str


class UpdateStatusRequest(BaseModel):
    status: str  # 'new', 'in_progress', 'resolved'


class SupportMessageItem(BaseModel):
    id: int
    chat_id: str
    message_id: Optional[int] = None
    sender_type: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    username: Optional[str] = None
    text: str
    status: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationSummary(BaseModel):
    chat_id: str
    display_name: str
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    last_message: str
    last_message_time: datetime
    unread_count: int
    status: str
    total_messages: int


class SupportStatsResponse(BaseModel):
    bot_username: str
    total_conversations: int
    new_count: int
    in_progress_count: int
    resolved_count: int
    unread_messages: int


# ===================== ENDPOINTS =====================

@router.get("/stats", response_model=SupportStatsResponse)
def get_support_stats(db: Session = Depends(get_db)) -> Any:
    """Menejer va admin uchun support umumiy statistikasi."""
    # Barcha chat_id larni olish
    chats = db.query(SupportMessage.chat_id).distinct().all()
    chat_ids = [c[0] for c in chats]

    total_conversations = len(chat_ids)
    unread_messages = db.query(SupportMessage).filter(
        SupportMessage.sender_type == "user",
        SupportMessage.is_read == False,
    ).count()

    new_count = 0
    in_prog_count = 0
    resolved_count = 0

    for cid in chat_ids:
        latest = db.query(SupportMessage).filter(SupportMessage.chat_id == cid).order_by(SupportMessage.id.desc()).first()
        if latest:
            if latest.status == "resolved":
                resolved_count += 1
            elif latest.status == "in_progress":
                in_prog_count += 1
            else:
                new_count += 1

    return SupportStatsResponse(
        bot_username=BOT_USERNAME,
        total_conversations=total_conversations,
        new_count=new_count,
        in_progress_count=in_prog_count,
        resolved_count=resolved_count,
        unread_messages=unread_messages,
    )


@router.get("/conversations", response_model=List[ConversationSummary])
def get_conversations(
    status_filter: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
) -> Any:
    """Barcha Telegram muloqotlari ro'yxatini olish."""
    chats = db.query(SupportMessage.chat_id).distinct().all()
    results: List[ConversationSummary] = []

    for c in chats:
        cid = c[0]
        # Oxirgi xabar
        latest = db.query(SupportMessage).filter(
            SupportMessage.chat_id == cid
        ).order_by(SupportMessage.id.desc()).first()

        if not latest:
            continue

        if status_filter and latest.status != status_filter:
            continue

        # Ism aniqlash (birorta xabardan user info topish)
        user_info_msg = db.query(SupportMessage).filter(
            SupportMessage.chat_id == cid,
            SupportMessage.first_name != None,
        ).first() or latest

        name_parts = [user_info_msg.first_name or "", user_info_msg.last_name or ""]
        clean_name = " ".join(p for p in name_parts if p).strip()
        if not clean_name:
            clean_name = f"@{user_info_msg.username}" if user_info_msg.username else f"User {cid}"

        if search:
            q = search.lower()
            match_name = clean_name.lower().find(q) >= 0
            match_text = (latest.text or "").lower().find(q) >= 0
            match_cid = cid.lower().find(q) >= 0
            if not (match_name or match_text or match_cid):
                continue

        unread_count = db.query(SupportMessage).filter(
            SupportMessage.chat_id == cid,
            SupportMessage.sender_type == "user",
            SupportMessage.is_read == False,
        ).count()

        total_messages = db.query(SupportMessage).filter(
            SupportMessage.chat_id == cid
        ).count()

        results.append(
            ConversationSummary(
                chat_id=cid,
                display_name=clean_name,
                username=user_info_msg.username,
                first_name=user_info_msg.first_name,
                last_name=user_info_msg.last_name,
                last_message=latest.text[:120],
                last_message_time=latest.created_at,
                unread_count=unread_count,
                status=latest.status,
                total_messages=total_messages,
            )
        )

    # Oxirgi xabar vaqti bo'yicha saralash
    results.sort(key=lambda x: x.last_message_time, reverse=True)
    return results


@router.get("/conversations/{chat_id}", response_model=List[SupportMessageItem])
def get_conversation_messages(
    chat_id: str,
    db: Session = Depends(get_db),
) -> Any:
    """Bitta chatning barcha yozishmalarini olish va o'qilgan deb belgilash."""
    messages = db.query(SupportMessage).filter(
        SupportMessage.chat_id == chat_id
    ).order_by(SupportMessage.id.asc()).all()

    # O'qilmagan xabarlarni o'qilgan qilish
    has_unread = False
    for msg in messages:
        if msg.sender_type == "user" and not msg.is_read:
            msg.is_read = True
            has_unread = True

    if has_unread:
        db.commit()

    return messages


@router.post("/conversations/{chat_id}/reply", response_model=SupportMessageItem)
def reply_to_conversation(
    chat_id: str,
    payload: ReplyMessageRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """Admin yoki menejer nomidan Telegram foydalanuvchisiga javob yuborish."""
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Javob matni bo'sh bo'lishi mumkin emas")

    # 1. Telegram Bot API orqali xabarni yuboramiz
    try:
        tg_res = TelegramBotService.send_telegram_message(chat_id=chat_id, text=text)
        tg_msg_id = tg_res.get("result", {}).get("message_id")
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"Telegramga xabar yuborishda xatolik yuz berdi: {str(e)}",
        )

    # 2. Xabarni DB ga yozamiz
    admin_id = current_user.id if current_user else None

    # Statusni 'in_progress' ga o'tkazamiz
    db.query(SupportMessage).filter(
        SupportMessage.chat_id == chat_id,
        SupportMessage.status == "new",
    ).update({"status": "in_progress"})

    admin_msg = SupportMessage(
        chat_id=chat_id,
        message_id=tg_msg_id,
        sender_type="admin",
        text=text,
        status="in_progress",
        is_read=True,
        admin_id=admin_id,
    )
    db.add(admin_msg)
    db.commit()
    db.refresh(admin_msg)

    return admin_msg


@router.put("/conversations/{chat_id}/status")
def update_conversation_status(
    chat_id: str,
    payload: UpdateStatusRequest,
    db: Session = Depends(get_db),
) -> Any:
    """Muloqot holatini o'zgartirish (new, in_progress, resolved)."""
    valid_statuses = ["new", "in_progress", "resolved"]
    if payload.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Status quyidagilardan biri bo'lishi kerak: {valid_statuses}")

    db.query(SupportMessage).filter(
        SupportMessage.chat_id == chat_id
    ).update({"status": payload.status})
    db.commit()

    return {"ok": True, "chat_id": chat_id, "status": payload.status}


@router.post("/telegram-webhook")
def telegram_webhook_handler(
    update: Dict[str, Any],
    db: Session = Depends(get_db),
) -> Any:
    """Telegram Webhook kelganda xabarni qayta ishlash."""
    msg = TelegramBotService.process_update(update, db)
    return {"ok": True, "processed": msg is not None}
