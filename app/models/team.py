from sqlalchemy import Column, Integer, String, Text
from app.database import Base


class ShowcaseTeamMember(Base):
    """Platforma ko'rgazmali jamoa a'zolari ('JAMOA / Loyiha a'zolari' bloki uchun)."""
    __tablename__ = "showcase_team_members"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)   # Familiya Ism
    role_title = Column(String(150), nullable=False)  # CEO, Developer, Designer, etc.
    avatar_url = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)
    order = Column(Integer, default=0)
