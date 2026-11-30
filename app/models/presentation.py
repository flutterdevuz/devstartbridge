from datetime import datetime
import uuid
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Presentation(Base):
    """DevStartBridge - Investor Pitch Deck prezentatsiya modeli."""
    __tablename__ = "presentations"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String(64), unique=True, index=True, default=lambda: str(uuid.uuid4()))
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), index=True, nullable=True)

    title = Column(String(255), nullable=False, default="Startap Pitch Deck")
    theme = Column(String(64), nullable=False, default="cyber_navy")
    language = Column(String(10), nullable=False, default="uz")
    audience = Column(String(50), nullable=False, default="investor")

    # To'liq pitch deck ma'lumotlari: { title, theme, slides: [...] }
    data = Column(JSON, nullable=False)

    # Investorga ulashish tokeni va statistikasi
    share_token = Column(String(64), unique=True, index=True, nullable=True)
    is_public = Column(Boolean, default=False, nullable=False)
    views_count = Column(Integer, default=0, nullable=False)
    expires_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    owner = relationship("User", backref="presentations")
    project = relationship("Project", backref="presentations")
