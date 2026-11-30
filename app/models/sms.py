from datetime import datetime, timedelta
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.database import Base


class SMSVerification(Base):
    """
    Telefon raqam orqali SMS OTP tasdiqlash modeli.
    (Mobil ilovadagi 4 xonali kod kiritish oynalari uchun)
    """
    __tablename__ = "sms_verifications"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(50), index=True, nullable=False)
    email = Column(String(255), nullable=True)
    code = Column(String(10), nullable=False)  # Masalan: "5555"
    is_verified = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    @property
    def is_expired(self) -> bool:
        return datetime.utcnow() > self.expires_at
