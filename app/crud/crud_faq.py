from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.faq import FAQItem
from app.models.team import ShowcaseTeamMember


def get_faqs(db: Session, category: Optional[str] = None) -> List[FAQItem]:
    query = db.query(FAQItem).filter(FAQItem.is_active == True)
    if category:
        query = query.filter(FAQItem.category == category)
    return query.order_by(FAQItem.order.asc()).all()


def get_showcase_team(db: Session) -> List[ShowcaseTeamMember]:
    return db.query(ShowcaseTeamMember).order_by(ShowcaseTeamMember.order.asc()).all()
