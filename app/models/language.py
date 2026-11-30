from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.database import Base


class Language(Base):
    """Qo'llab-quvvatlanadigan tillar jadvali (uz, uz_cyrl, ru, en)."""
    __tablename__ = "languages"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False, index=True)  # uz, uz_cyrl, ru, en
    name = Column(String(100), nullable=False)                         # O'zbekcha, Ruscha, etc.
    native_name = Column(String(100), nullable=False)                  # O'zbekcha, Ўзбекча, Русский, English
    is_active = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
