from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class CanvaIntegration(Base):
    """Foydalanuvchining ulangan Canva akkaunti va shifrlangan tokenlari."""
    __tablename__ = "canva_integrations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=False)
    
    # Shifrlangan access va refresh tokenlar (Fernet orqali)
    encrypted_access_token = Column(Text, nullable=False)
    encrypted_refresh_token = Column(Text, nullable=True)
    
    token_type = Column(String(50), default="Bearer", nullable=False)
    expires_at = Column(DateTime, nullable=True)
    scope = Column(Text, nullable=True)
    
    # Canva foydalanuvchi ma'lumotlari
    canva_user_id = Column(String(100), nullable=True)
    canva_user_name = Column(String(255), nullable=True)
    
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", backref="canva_integration")


class CanvaAuthState(Base):
    """OAuth 2.0 PKCE vaqtincha davlat (state va code_verifier) yozuvlari."""
    __tablename__ = "canva_auth_states"

    id = Column(Integer, primary_key=True, index=True)
    state = Column(String(128), unique=True, index=True, nullable=False)
    code_verifier = Column(String(255), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)
