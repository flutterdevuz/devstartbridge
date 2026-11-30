import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class BookmarkType(str, enum.Enum):
    CANDIDATE = "CANDIDATE"  # Saqlangan mutaxassis/nomzod
    VACANCY = "VACANCY"      # Saqlangan startap vakansiyasi


class Bookmark(Base):
    """
    Saqlanganlar (Bookmarks / Saved items) modeli:
    Foydalanuvchi qiziqqan mutaxassis yoki startap vakansiyasini saqlab qo'yishi uchun.
    """
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    item_type = Column(Enum(BookmarkType), nullable=False)
    item_id = Column(Integer, nullable=False)  # SpecialistProfile ID yoki ProjectRole ID
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "item_type", "item_id", name="uq_user_item_bookmark"),
    )
