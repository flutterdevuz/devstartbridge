from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class SupportMessage(Base):
    """Telegram Support Bot (@devstartbridgesupportbot) orqali kelgan va yuborilgan murojaatlar."""
    __tablename__ = "support_messages"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(String(64), index=True, nullable=False)  # Telegram Chat ID
    message_id = Column(Integer, nullable=True)               # Telegram Message ID
    telegram_user_id = Column(String(64), nullable=True)      # Telegram User ID
    sender_type = Column(String(20), default="user")          # 'user', 'admin', 'bot'
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    username = Column(String(100), nullable=True)             # @username
    text = Column(Text, nullable=False)
    status = Column(String(20), default="new")                # 'new', 'in_progress', 'resolved'
    is_read = Column(Boolean, default=False)                  # Admin o'qiganligi
    reply_to_message_id = Column(Integer, nullable=True)
    admin_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    admin = relationship("User", foreign_keys=[admin_id])

    @property
    def sender_display_name(self) -> str:
        parts = [self.first_name or "", self.last_name or ""]
        name = " ".join(p for p in parts if p).strip()
        if not name:
            if self.username:
                return f"@{self.username}"
            return f"User {self.chat_id}"
        if self.username:
            return f"{name} (@{self.username})"
        return name
