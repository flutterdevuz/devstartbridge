import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, JSON, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class PaymentOrderStatus(str, enum.Enum):
    CREATED = "CREATED"                    # Bir martalik kod yaratildi
    WAITING_RECEIPT = "WAITING_RECEIPT"    # Botda kod kiritildi, kvitansiya kutilmoqda
    UNDER_REVIEW = "UNDER_REVIEW"          # Kvitansiya (PDF/rasm) yuklandi, admin tekshirmoqda
    APPROVED = "APPROVED"                  # Admin tasdiqladi, Pro faollashtirildi
    REJECTED = "REJECTED"                  # Admin rad etdi
    EXPIRED = "EXPIRED"                    # Kod muddati tugadi


class PaymentSettings(Base):
    """Admin panel orqali boshqariladigan to'lov va Pro ta'rif sozlamalari."""
    __tablename__ = "payment_settings"

    id = Column(Integer, primary_key=True, index=True)
    card_number = Column(String(30), default="8600 1234 5678 9012", nullable=False)
    card_holder = Column(String(100), default="DEVSTARTBRIDGE PLATFORM", nullable=False)
    bank_name = Column(String(100), default="Kapitalbank", nullable=False)
    
    monthly_price = Column(Integer, default=50000, nullable=False)  # 50,000 so'm
    discount_active = Column(Boolean, default=False, nullable=False)
    discount_percent = Column(Integer, default=0, nullable=False)   # masalan, 20%
    discount_price = Column(Integer, default=50000, nullable=False) # Chegirmali narx
    promo_text = Column(String(255), default="🔥 Maxsus taklif! Birinchi oy uchun chegirma", nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PaymentOrder(Base):
    """Startapperlar uchun Pro ta'rifga bir martalik to'lov arizalari."""
    __tablename__ = "payment_orders"

    id = Column(Integer, primary_key=True, index=True)
    payment_code = Column(String(32), unique=True, index=True, nullable=False)  # Masalan: PAY-748921
    
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    
    amount = Column(Integer, default=50000, nullable=False)          # Yakuniy to'lov summasi (so'm)
    original_amount = Column(Integer, default=50000, nullable=False) # Asl narxi
    discount_applied = Column(Integer, default=0, nullable=False)    # Chegirma miqdori
    plan_duration_days = Column(Integer, default=30, nullable=False) # 30 kunlik Pro obuna
    
    status = Column(Enum(PaymentOrderStatus), default=PaymentOrderStatus.CREATED, nullable=False, index=True)
    
    # Telegram Bot orqali bog'lanish
    telegram_chat_id = Column(String(64), nullable=True, index=True)
    telegram_user_id = Column(String(64), nullable=True)
    telegram_username = Column(String(100), nullable=True)
    
    # Yuklangan kvitansiya (PDF yoki rasm)
    receipt_file_url = Column(String(500), nullable=True)
    receipt_file_id = Column(String(255), nullable=True)   # Telegram File ID
    receipt_file_name = Column(String(255), nullable=True)
    
    # Admin moderatsiyasi
    admin_notes = Column(Text, nullable=True)
    reviewed_by_admin_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    project = relationship("Project", foreign_keys=[project_id])
    reviewed_by = relationship("User", foreign_keys=[reviewed_by_admin_id])
