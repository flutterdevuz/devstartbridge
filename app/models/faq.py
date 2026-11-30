from sqlalchemy import Column, Integer, String, Text, Boolean
from app.database import Base


class FAQItem(Base):
    """Ko'p beriladigan savollar (FAQ)."""
    __tablename__ = "faq_items"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(String(500), nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(100), default="Umumiy")
    order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
