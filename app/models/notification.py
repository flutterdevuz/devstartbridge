from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Notification(Base):
    """Foydalanuvchi bildirishnomalari ('Bildirgi' bo'limi)."""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    title = Column(String(255), nullable=False)    # "EduPay arizani qabul qildi!", "GamePlay shartnoma yubordi."
    subtitle = Column(String(255), nullable=True)  # Subtitle
    message = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False)
    action_url = Column(String(500), nullable=True)
    has_action = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User")
