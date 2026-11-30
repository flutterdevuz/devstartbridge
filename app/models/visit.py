from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base


class SiteVisit(Base):
    """Platforma umumiy tashriflarini hisoblagich (Site Visits Tracking)."""
    __tablename__ = "site_visits"

    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    path = Column(String(200), default="/")
    visited_at = Column(DateTime, default=datetime.utcnow, index=True)
