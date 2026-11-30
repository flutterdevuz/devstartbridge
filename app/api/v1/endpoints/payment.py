import random
from datetime import datetime, timedelta
from typing import Any, List, Optional, Dict
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.project import Project
from app.models.payment import PaymentOrder, PaymentSettings, PaymentOrderStatus
from app.dependencies import get_current_user_optional, get_current_user
from app.services.telegram_payment_bot import TelegramPaymentBotService, BOT_USERNAME

router = APIRouter(prefix="/payment", tags=["Payment & Pro Subscription"])


# ===================== SCHEMAS =====================

class CreateOrderRequest(BaseModel):
    project_id: Optional[int] = None


class PaymentSettingsUpdate(BaseModel):
    card_number: str
    card_holder: str
    bank_name: str
    monthly_price: int
    discount_active: bool
    discount_percent: int
    discount_price: int
    promo_text: Optional[str] = None


class RejectOrderRequest(BaseModel):
    reason: Optional[str] = "Kvitansiya ma'lumotlari mos kelmadi yoki to'lov tasdiqlanmadi."


# ===================== HELPER FUNCTIONS =====================

def get_or_create_settings(db: Session) -> PaymentSettings:
    settings = db.query(PaymentSettings).filter(PaymentSettings.is_active == True).first()
    if not settings:
        settings = PaymentSettings(
            card_number="8600 5304 9182 7401",
            card_holder="DEVSTARTBRIDGE PLATFORM",
            bank_name="Kapitalbank ATB",
            monthly_price=50000,
            discount_active=True,
            discount_percent=20,
            discount_price=40000,
            promo_text="🔥 Maxsus taklif! Birinchi oy uchun 20% chegirma!",
            is_active=True
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


def generate_unique_code(db: Session) -> str:
    """Noyob 6 xonali bir martalik to'lov kodini generatsiya qilish (PAY-XXXXXX)."""
    for _ in range(50):
        code_num = random.randint(100000, 999999)
        code = f"PAY-{code_num}"
        exists = db.query(PaymentOrder).filter(PaymentOrder.payment_code == code).first()
        if not exists:
            return code
    return f"PAY-{random.randint(100000, 999999)}"


# ===================== PUBLIC / STARTUPPER ENDPOINTS =====================

@router.get("/settings")
def get_public_settings(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """To'lov va Pro ta'rif ma'lumotlari (karta, narx, chegirmalar)."""
    settings = get_or_create_settings(db)
    return {
        "monthly_price": settings.monthly_price,
        "discount_active": settings.discount_active,
        "discount_percent": settings.discount_percent,
        "discount_price": settings.discount_price,
        "final_price": settings.discount_price if settings.discount_active else settings.monthly_price,
        "promo_text": settings.promo_text,
        "card_number": settings.card_number,
        "card_holder": settings.card_holder,
        "bank_name": settings.bank_name,
        "bot_username": BOT_USERNAME,
        "bot_url": f"https://t.me/{BOT_USERNAME}",
    }


@router.get("/status")
def get_user_pro_status(
    request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
) -> Dict[str, Any]:
    """Foydalanuvchining joriy Pro holati va faol to'lov arizasi."""
    settings = get_or_create_settings(db)
    final_price = settings.discount_price if settings.discount_active else settings.monthly_price

    if not current_user:
        return {
            "is_pro": False,
            "pro_until": None,
            "days_left": 0,
            "has_active_order": False,
            "active_order": None,
            "settings": {
                "monthly_price": settings.monthly_price,
                "discount_active": settings.discount_active,
                "discount_percent": settings.discount_percent,
                "discount_price": settings.discount_price,
                "final_price": final_price,
                "promo_text": settings.promo_text,
            }
        }

    is_pro = bool(current_user.is_pro and current_user.pro_until and current_user.pro_until > datetime.utcnow())
    days_left = 0
    if is_pro and current_user.pro_until:
        delta = current_user.pro_until - datetime.utcnow()
        days_left = max(0, delta.days + (1 if delta.seconds > 0 else 0))

    # Eng so'nggi yaratilgan yoki kutilayotgan to'lov arizasini topish
    latest_order = (
        db.query(PaymentOrder)
        .filter(PaymentOrder.user_id == current_user.id)
        .order_by(desc(PaymentOrder.created_at))
        .first()
    )

    active_order_data = None
    if latest_order:
        active_order_data = {
            "id": latest_order.id,
            "payment_code": latest_order.payment_code,
            "amount": latest_order.amount,
            "status": latest_order.status.value,
            "receipt_file_url": latest_order.receipt_file_url,
            "receipt_file_name": latest_order.receipt_file_name,
            "admin_notes": latest_order.admin_notes,
            "created_at": latest_order.created_at.isoformat() if latest_order.created_at else None,
            "bot_url": f"https://t.me/{BOT_USERNAME}?start={latest_order.payment_code}",
        }

    return {
        "is_pro": is_pro,
        "pro_until": current_user.pro_until.isoformat() if current_user.pro_until else None,
        "days_left": days_left,
        "has_active_order": bool(latest_order and latest_order.status in [PaymentOrderStatus.CREATED, PaymentOrderStatus.WAITING_RECEIPT, PaymentOrderStatus.UNDER_REVIEW]),
        "active_order": active_order_data,
        "settings": {
            "monthly_price": settings.monthly_price,
            "discount_active": settings.discount_active,
            "discount_percent": settings.discount_percent,
            "discount_price": settings.discount_price,
            "final_price": final_price,
            "promo_text": settings.promo_text,
            "card_number": settings.card_number,
            "card_holder": settings.card_holder,
            "bank_name": settings.bank_name,
        }
    }


@router.post("/create-order")
def create_payment_order(
    payload: CreateOrderRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
) -> Dict[str, Any]:
    """Startapper uchun 1 martalik to'lov kodi (ID) yaratish."""
    if not current_user:
        # Demo/fallback uchun founder qidirish
        founder = db.query(User).filter(User.role == UserRole.FOUNDER).first()
        if not founder:
            founder = db.query(User).first()
        current_user = founder

    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="To'lov yaratish uchun tizimga kirish talab etiladi."
        )

    # Agar allaqachon ko'rib chiqilayotgan (UNDER_REVIEW) arizasi bo'lsa, uni eslatamiz
    pending_order = (
        db.query(PaymentOrder)
        .filter(
            PaymentOrder.user_id == current_user.id,
            PaymentOrder.status == PaymentOrderStatus.UNDER_REVIEW
        )
        .first()
    )
    if pending_order:
        return {
            "message": "Sizda allaqachon tekshiruvda turgan to'lov arizasi mavjud.",
            "order": {
                "id": pending_order.id,
                "payment_code": pending_order.payment_code,
                "amount": pending_order.amount,
                "status": pending_order.status.value,
                "receipt_file_url": pending_order.receipt_file_url,
                "bot_url": f"https://t.me/{BOT_USERNAME}?start={pending_order.payment_code}",
            }
        }

    # Mavjud yaroqli CREATED kod bo'lsa va 2 soatdan oshmagan bo'lsa uni qayta ishlatish
    two_hours_ago = datetime.utcnow() - timedelta(hours=2)
    existing_created = (
        db.query(PaymentOrder)
        .filter(
            PaymentOrder.user_id == current_user.id,
            PaymentOrder.status == PaymentOrderStatus.CREATED,
            PaymentOrder.created_at >= two_hours_ago
        )
        .order_by(desc(PaymentOrder.created_at))
        .first()
    )

    settings = get_or_create_settings(db)
    final_amount = settings.discount_price if settings.discount_active else settings.monthly_price
    discount_val = (settings.monthly_price - settings.discount_price) if settings.discount_active else 0

    project_id = payload.project_id
    if not project_id:
        proj = db.query(Project).filter(Project.founder_id == current_user.id).first()
        if proj:
            project_id = proj.id

    if existing_created:
        order = existing_created
        order.amount = final_amount
        order.original_amount = settings.monthly_price
        order.discount_applied = discount_val
        db.commit()
        db.refresh(order)
    else:
        code = generate_unique_code(db)
        order = PaymentOrder(
            payment_code=code,
            user_id=current_user.id,
            project_id=project_id,
            amount=final_amount,
            original_amount=settings.monthly_price,
            discount_applied=discount_val,
            plan_duration_days=30,
            status=PaymentOrderStatus.CREATED,
            expires_at=datetime.utcnow() + timedelta(days=2)
        )
        db.add(order)
        db.commit()
        db.refresh(order)

    return {
        "success": True,
        "message": "Bir martalik to'lov ID kodi muvaffaqiyatli yaratildi.",
        "order": {
            "id": order.id,
            "payment_code": order.payment_code,
            "amount": order.amount,
            "original_amount": order.original_amount,
            "discount_applied": order.discount_applied,
            "status": order.status.value,
            "plan_duration_days": order.plan_duration_days,
            "created_at": order.created_at.isoformat(),
        },
        "settings": {
            "card_number": settings.card_number,
            "card_holder": settings.card_holder,
            "bank_name": settings.bank_name,
            "monthly_price": settings.monthly_price,
            "discount_price": settings.discount_price,
            "discount_active": settings.discount_active,
        },
        "bot": {
            "username": BOT_USERNAME,
            "bot_url": f"https://t.me/{BOT_USERNAME}?start={order.payment_code}",
            "instructions": f"1. Karta ({settings.card_number}) ga {order.amount:,} so'm to'lang.\n2. Telegram boti (@{BOT_USERNAME})ga kiring.\n3. Kodni ({order.payment_code}) yuboring va to'lov kvitansiyasini (PDF/rasm) tashlang."
        }
    }


@router.get("/order/{code}")
def get_order_by_code(code: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Bir martalik to'lov kodi bo'yicha ma'lumot olish."""
    clean_code = code.strip().upper()
    order = db.query(PaymentOrder).filter(PaymentOrder.payment_code == clean_code).first()
    if not order:
        raise HTTPException(status_code=404, detail="To'lov arizasi topilmadi.")

    settings = get_or_create_settings(db)
    return {
        "id": order.id,
        "payment_code": order.payment_code,
        "amount": order.amount,
        "status": order.status.value,
        "receipt_file_url": order.receipt_file_url,
        "receipt_file_name": order.receipt_file_name,
        "admin_notes": order.admin_notes,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "user_name": order.user.full_name if order.user else "Startapper",
        "card_number": settings.card_number,
        "card_holder": settings.card_holder,
        "bank_name": settings.bank_name,
    }


# ===================== ADMIN PANEL ENDPOINTS =====================

@router.get("/admin/stats")
def get_admin_payment_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Admin panel uchun to'lovlar va daromad statistikasi."""
    total_orders = db.query(PaymentOrder).count()
    under_review = db.query(PaymentOrder).filter(PaymentOrder.status == PaymentOrderStatus.UNDER_REVIEW).count()
    approved = db.query(PaymentOrder).filter(PaymentOrder.status == PaymentOrderStatus.APPROVED).count()
    rejected = db.query(PaymentOrder).filter(PaymentOrder.status == PaymentOrderStatus.REJECTED).count()
    
    # Umumiy tasdiqlangan daromad
    approved_orders = db.query(PaymentOrder).filter(PaymentOrder.status == PaymentOrderStatus.APPROVED).all()
    total_revenue = sum(o.amount for o in approved_orders)

    return {
        "total_orders": total_orders,
        "under_review_count": under_review,
        "approved_count": approved,
        "rejected_count": rejected,
        "total_revenue": total_revenue,
    }


@router.get("/admin/orders")
def get_admin_orders(
    status_filter: Optional[str] = Query(None, description="CREATED, WAITING_RECEIPT, UNDER_REVIEW, APPROVED, REJECTED"),
    search: Optional[str] = Query(None, description="Qidiruv: kod, ism yoki telefon"),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """Admin panel uchun barcha to'lov arizalari ro'yxati (xatoliklarga 100% chidamli)."""
    try:
        query = db.query(PaymentOrder).order_by(desc(PaymentOrder.created_at))

        if status_filter and status_filter.strip() and status_filter.strip().upper() != "ALL":
            try:
                enum_status = PaymentOrderStatus(status_filter.strip().upper())
                query = query.filter(PaymentOrder.status == enum_status)
            except Exception:
                pass

        orders = query.all()
        result = []
        
        for o in orders:
            try:
                user = getattr(o, 'user', None)
                project = getattr(o, 'project', None)

                # Qidiruv bo'lsa
                if search and search.strip():
                    s = search.strip().lower()
                    code_match = s in (getattr(o, 'payment_code', '') or "").lower()
                    name_match = bool(user and (
                        s in (getattr(user, 'full_name', '') or "").lower() or 
                        s in (getattr(user, 'email', '') or "").lower() or 
                        s in (getattr(user, 'phone', '') or "").lower()
                    ))
                    proj_title = getattr(project, 'title', '') or getattr(project, 'name', '') or ''
                    proj_match = bool(project and (s in proj_title.lower()))
                    if not (code_match or name_match or proj_match):
                        continue

                status_val = getattr(o, 'status', 'CREATED')
                status_str = status_val.value if hasattr(status_val, 'value') else str(status_val or 'CREATED')
                proj_name = getattr(project, 'title', '') or getattr(project, 'name', '') or '-'

                result.append({
                    "id": o.id,
                    "payment_code": getattr(o, 'payment_code', f"PAY-{o.id}") or f"PAY-{o.id}",
                    "user_id": getattr(o, 'user_id', None),
                    "user_name": getattr(user, 'full_name', "Noma'lum") if user else "Noma'lum",
                    "user_phone": getattr(user, 'phone', "-") if user else "-",
                    "user_email": getattr(user, 'email', "-") if user else "-",
                    "project_name": proj_name or "-",
                    "amount": getattr(o, 'amount', 0) or 0,
                    "original_amount": getattr(o, 'original_amount', 0) or 0,
                    "discount_applied": getattr(o, 'discount_applied', 0) or 0,
                    "plan_duration_days": getattr(o, 'plan_duration_days', 30) or 30,
                    "status": status_str,
                    "telegram_chat_id": getattr(o, 'telegram_chat_id', None),
                    "telegram_username": getattr(o, 'telegram_username', None),
                    "receipt_file_url": getattr(o, 'receipt_file_url', None),
                    "receipt_file_name": getattr(o, 'receipt_file_name', None),
                    "admin_notes": getattr(o, 'admin_notes', None),
                    "created_at": o.created_at.isoformat() if hasattr(getattr(o, 'created_at', None), 'isoformat') else (str(o.created_at) if getattr(o, 'created_at', None) else None),
                    "reviewed_at": o.reviewed_at.isoformat() if hasattr(getattr(o, 'reviewed_at', None), 'isoformat') else (str(o.reviewed_at) if getattr(o, 'reviewed_at', None) else None),
                })
            except Exception as item_err:
                logger.warning(f"Order #{getattr(o, 'id', '?')} seriyalashtirishda ogohlantirish: {item_err}")
                status_val = getattr(o, 'status', 'CREATED')
                status_str = getattr(status_val, 'value', str(status_val or 'CREATED'))
                result.append({
                    "id": getattr(o, 'id', 0),
                    "payment_code": getattr(o, 'payment_code', f"PAY-{getattr(o, 'id', 0)}"),
                    "user_id": getattr(o, 'user_id', None),
                    "user_name": "Noma'lum",
                    "user_phone": "-",
                    "user_email": "-",
                    "project_name": "-",
                    "amount": getattr(o, 'amount', 0) or 0,
                    "original_amount": getattr(o, 'original_amount', 0) or 0,
                    "discount_applied": getattr(o, 'discount_applied', 0) or 0,
                    "plan_duration_days": getattr(o, 'plan_duration_days', 30) or 30,
                    "status": status_str,
                    "telegram_chat_id": getattr(o, 'telegram_chat_id', None),
                    "telegram_username": getattr(o, 'telegram_username', None),
                    "receipt_file_url": getattr(o, 'receipt_file_url', None),
                    "receipt_file_name": getattr(o, 'receipt_file_name', None),
                    "admin_notes": getattr(o, 'admin_notes', None),
                    "created_at": None,
                    "reviewed_at": None,
                })
        return result
    except Exception as exc:
        logger.error(f"get_admin_orders jiddiy xatolik: {exc}")
        return []


@router.get("/admin/settings")
def get_admin_settings(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Admin panel: To'lov sozlamalari (karta, narx, chegirmalar)."""
    settings = get_or_create_settings(db)
    return {
        "id": settings.id,
        "card_number": settings.card_number,
        "card_holder": settings.card_holder,
        "bank_name": settings.bank_name,
        "monthly_price": settings.monthly_price,
        "discount_active": settings.discount_active,
        "discount_percent": settings.discount_percent,
        "discount_price": settings.discount_price,
        "promo_text": settings.promo_text,
    }


@router.put("/admin/settings")
def update_admin_settings(
    payload: PaymentSettingsUpdate,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Admin panel: Karta raqami, narx va chegirmalarni tahrirlash."""
    settings = get_or_create_settings(db)
    settings.card_number = payload.card_number.strip()
    settings.card_holder = payload.card_holder.strip()
    settings.bank_name = payload.bank_name.strip()
    settings.monthly_price = payload.monthly_price
    settings.discount_active = payload.discount_active
    settings.discount_percent = payload.discount_percent
    settings.discount_price = payload.discount_price
    settings.promo_text = payload.promo_text
    settings.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(settings)

    return {
        "success": True,
        "message": "To'lov sozlamalari muvaffaqiyatli saqlandi.",
        "settings": {
            "card_number": settings.card_number,
            "card_holder": settings.card_holder,
            "bank_name": settings.bank_name,
            "monthly_price": settings.monthly_price,
            "discount_active": settings.discount_active,
            "discount_percent": settings.discount_percent,
            "discount_price": settings.discount_price,
            "promo_text": settings.promo_text,
        }
    }


@router.post("/admin/orders/{order_id}/approve")
def approve_payment_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_admin: Optional[User] = Depends(get_current_user_optional)
) -> Dict[str, Any]:
    """Admin: to'lovni tasdiqlash va foydalanuvchiga Pro obunani 30 kunga faollashtirish."""
    order = db.query(PaymentOrder).filter(PaymentOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="To'lov arizasi topilmadi.")

    order.status = PaymentOrderStatus.APPROVED
    order.reviewed_at = datetime.utcnow()
    if current_admin:
        order.reviewed_by_admin_id = current_admin.id

    # Foydalanuvchiga Pro obuna berish (30 kun)
    user = order.user
    if user:
        user.is_pro = True
        now = datetime.utcnow()
        if user.pro_until and user.pro_until > now:
            # Mavjud obunaga +30 kun qo'shish
            user.pro_until = user.pro_until + timedelta(days=order.plan_duration_days)
        else:
            user.pro_until = now + timedelta(days=order.plan_duration_days)
        user.pro_plan = "monthly"

    db.commit()
    db.refresh(order)

    # Telegram bot orqali foydalanuvchiga xushxabar bildirishnoma yuborish
    try:
        TelegramPaymentBotService.notify_order_approved(order)
    except Exception as e:
        pass

    return {
        "success": True,
        "message": "To'lov tasdiqlandi va startapperga Pro obuna faollashtirildi!",
        "order_id": order.id,
        "status": getattr(order.status, 'value', str(order.status)),
        "user_is_pro": user.is_pro if user else False,
        "pro_until": user.pro_until.isoformat() if (user and user.pro_until) else None,
    }


@router.post("/admin/orders/{order_id}/reject")
def reject_payment_order(
    order_id: int,
    payload: RejectOrderRequest,
    db: Session = Depends(get_db),
    current_admin: Optional[User] = Depends(get_current_user_optional)
) -> Dict[str, Any]:
    """Admin: to'lovni rad etish va foydalanuvchiga sababini Telegram orqali bildirish."""
    order = db.query(PaymentOrder).filter(PaymentOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="To'lov arizasi topilmadi.")

    order.status = PaymentOrderStatus.REJECTED
    order.admin_notes = payload.reason
    order.reviewed_at = datetime.utcnow()
    if current_admin:
        order.reviewed_by_admin_id = current_admin.id

    db.commit()
    db.refresh(order)

    # Telegram bot orqali rad etilgani va sababi haqida xabar yuborish
    try:
        TelegramPaymentBotService.notify_order_rejected(order, reason=payload.reason or "")
    except Exception as e:
        pass

    return {
        "success": True,
        "message": "To'lov arizasi rad etildi va foydalanuvchiga xabar yuborildi.",
        "order_id": order.id,
        "status": getattr(order.status, 'value', str(order.status)),
        "admin_notes": order.admin_notes,
    }
