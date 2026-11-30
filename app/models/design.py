from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Design(Base):
    """DevStudio - Foydalanuvchining dizayn hujjati."""
    __tablename__ = "designs"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String(64), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False, default="Nomsiz Dizayn")
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    
    width = Column(Integer, default=1920, nullable=False)
    height = Column(Integer, default=1080, nullable=False)
    
    # Hujjatning to'liq JSON sxemasi (pages, background, elements)
    document_data = Column(JSON, nullable=False)
    
    thumbnail_url = Column(String(500), nullable=True)
    version = Column(Integer, default=1, nullable=False)
    
    is_template = Column(Boolean, default=False, nullable=False, index=True)
    template_category = Column(String(100), nullable=True, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    owner = relationship("User", backref="designs")


class DesignAsset(Base):
    """Dizayn muharriri uchun yuklangan rasm va fayllar."""
    __tablename__ = "design_assets"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    
    file_url = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_size = Column(Integer, default=0, nullable=False)
    mime_type = Column(String(100), default="image/png", nullable=False)
    
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    owner = relationship("User", backref="design_assets")
