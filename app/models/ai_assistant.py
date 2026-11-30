from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class AIAssistantSession(Base):
    """
    AI yordamchi suhbatlar tarixi (Suhbat sessiyalari).
    'Bugun', '1-oktyabr', '28-sentyabr' kabi sanalar bo'yicha guruhlanadi.
    """
    __tablename__ = "ai_assistant_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False, default="Yangi suhbat")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    messages = relationship("AIAssistantMessage", back_populates="session", cascade="all, delete-orphan", order_by="AIAssistantMessage.created_at")
    user = relationship("User")


class AIAssistantMessage(Base):
    """
    AI yordamchi bilan suhbat xabarlari.
    Foydalanuvchi yoki AI (assistant) javobi.
    """
    __tablename__ = "ai_assistant_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("ai_assistant_sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(50), nullable=False) # "user" yoki "assistant"
    content = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    session = relationship("AIAssistantSession", back_populates="messages")
