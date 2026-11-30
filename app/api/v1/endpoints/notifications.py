from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.notification import Notification
from app.dependencies import get_current_user
from app.services.firebase_service import FirebaseNotificationService

router = APIRouter(prefix="/notifications", tags=["Bildirgi va Xabarnomalar (Notifications)"])


class FCMTokenRequest(BaseModel):
    fcm_token: str = Field(..., description="Firebase Cloud Messaging qurilma tokeni")


@router.post("/fcm-token", summary="Foydalanuvchi FCM Push tokenini saqlash")
def register_fcm_token(
    payload: FCMTokenRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    token = payload.fcm_token.strip()
    current_user.fcm_token = token
    db.commit()
    return {
        "success": True,
        "message": "FCM qurilma tokeni muvaffaqiyatli saqlandi.",
        "user_id": current_user.id
    }


class NotificationResponse(BaseModel):
    id: int
    title: str
    subtitle: str | None = None
    message: str | None = None
    is_read: bool
    action_url: str | None = None
    has_action: bool = True
    created_at: datetime


class CreateNotificationRequest(BaseModel):
    recipient_user_id: int | None = None
    title: str
    message: str | None = None
    action_url: str | None = None


@router.post("", summary="Yangi bildirishnoma yaratish")
def create_notification(
    req: CreateNotificationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    target_user_id = req.recipient_user_id if req.recipient_user_id else current_user.id
    target_user = db.query(User).filter(User.id == target_user_id).first()

    notif = Notification(
        user_id=target_user_id,
        title=req.title,
        message=req.message,
        action_url=req.action_url,
        is_read=False
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)

    # Firebase Push yuborish (agar foydalanuvchida FCM token bo'lsa)
    push_sent = False
    if target_user and target_user.fcm_token:
        push_sent = FirebaseNotificationService.send_to_token(
            token=target_user.fcm_token,
            title=req.title,
            body=req.message or "",
            data={"action_url": req.action_url or "/", "notification_id": str(notif.id)}
        )

    return {
        "id": notif.id,
        "message": "Bildirishnoma muvaffaqiyatli saqlandi",
        "push_sent": push_sent
    }


@router.get("", response_model=List[NotificationResponse], summary="Barcha bildirishnomalar ('Bildirgi' ekrani)")
def list_my_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Bildirgi ekrani:**
    - `Aziz Eshmatov shartnomani qabul qildi` (o'qilmagan holatda ko'k belgi bilan)
    - `Aziz Baxtiyorov shartnomani qabul qildi`
    - `Ro'yxatdan o'tganingiz bilan tabriklaymiz!`
    """
    return db.query(Notification).filter(
        Notification.user_id == current_user.id
    ).order_by(Notification.created_at.desc()).all()


@router.patch("/{notification_id}/read", summary="Bildirishnomani o'qilgan deb belgilash")
def mark_notification_as_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    notif = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bildirishnoma topilmadi.")

    notif.is_read = True
    db.commit()
    return {"message": "O'qilgan deb belgilandi."}


@router.post("/mark-all-read", summary="Barcha bildirishnomalarni o'qilgan deb belgilash")
def mark_all_as_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).update({"is_read": True})
    db.commit()
    return {"message": "Barcha bildirishnomalar o'qildi."}
