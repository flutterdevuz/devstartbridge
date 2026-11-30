import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class ChatType(str, enum.Enum):
    DIRECT = "DIRECT"    # Ikki foydalanuvchi o'rtasidagi shaxsiy chat (Takliflar)
    GROUP = "GROUP"      # Startap loyihasi jamoa guruhi (Masalan: "EduPay guruhi")


class MessageType(str, enum.Enum):
    TEXT = "TEXT"
    FILE = "FILE"             # Portfolio.pdf, image1.jpg, ui-design.fig
    CONTRACT = "CONTRACT"     # Chat ichida jo'natilgan Shartnoma kartochkasi
    AI_BOT = "AI_BOT"         # AI Assistant (Bot) vazifalar va bildirishnomalari
    SYSTEM = "SYSTEM"         # "Aziz Eshmatov guruhga qo'shildi"


class ChatChannel(Base):
    """Muloqot xonasi (Guruh yoki Shaxsiy chat)."""
    __tablename__ = "chat_channels"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=True)  # Masalan: "EduPay guruhi" yoki nomzod ismi
    chat_type = Column(Enum(ChatType), default=ChatType.DIRECT)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=True)
    
    # Ikki kishilik chat bo'lsa
    user1_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    user2_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    
    # Videochat xonasi
    video_room_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    messages = relationship("ChatMessage", back_populates="channel", cascade="all, delete-orphan", order_by="ChatMessage.created_at.asc()")
    project = relationship("Project")


class ChatMessage(Base):
    """Muloqot xabarlari (Fayllar, AI Assistant va Shartnomalar bilan)."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(Integer, ForeignKey("chat_channels.id", ondelete="CASCADE"), nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    content = Column(Text, nullable=False)
    message_type = Column(Enum(MessageType), default=MessageType.TEXT)
    
    # Fayl biriktirilgan bo'lsa (Portfolio.pdf, 282.7 KB)
    file_name = Column(String(255), nullable=True)
    file_size_kb = Column(Float, nullable=True)
    file_url = Column(String(500), nullable=True)
    
    # Shartnoma biriktirilgan bo'lsa
    contract_id = Column(Integer, ForeignKey("digital_contracts.id", ondelete="SET NULL"), nullable=True)
    
    # AI bot va vazifalar
    is_ai_bot = Column(Boolean, default=False)
    deadline_text = Column(String(100), nullable=True)  # Masalan: "Deadline: bugun 18:00"
    
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    channel = relationship("ChatChannel", back_populates="messages")
    sender = relationship("User")
    contract = relationship("DigitalContract")
