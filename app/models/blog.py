from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class BlogPost(Base):
    """
    Blog va Maqolalar (Blog bo'limi).
    Muallif ma'lumotlari, sana, sarlavha, qisqacha tavsif va rasm.
    """
    __tablename__ = "blog_posts"

    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    author_name = Column(String(150), nullable=False, default="Elena Rodriguez")
    author_role = Column(String(150), nullable=False, default="Chief of Technology")
    author_avatar_url = Column(String(500), nullable=True)
    
    published_date = Column(String(50), default="12.03.2026") # "12.03.2026"
    title = Column(String(300), nullable=False)
    summary = Column(Text, nullable=False)
    content = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    tags = Column(JSON, default=list) # ["Tech", "Startups", "AI"]
    views_count = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    author = relationship("User")
