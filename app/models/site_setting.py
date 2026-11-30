from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from app.database import Base


class SiteSetting(Base):
    """Veb-sayt sozlamalari, matnlari, ikonkalari va bo'limlari (CMS)."""
    __tablename__ = "site_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(Text, nullable=False)  # JSON formatted string
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
