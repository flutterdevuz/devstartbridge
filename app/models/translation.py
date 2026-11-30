from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Index
from app.database import Base


class Translation(Base):
    """Polimorfik tarjimalar jadvali (i18n).
    Har qanday entity (loyiha, vakansiya, mutaxassis, hamkor, FAQ, sozlamalar)
    uchun 4 tilda tarjimalarni saqlaydi.
    """
    __tablename__ = "translations"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(100), nullable=False, index=True)  # project, specialist_profile, partner_company, faq_item, site_setting, system, etc.
    entity_id = Column(String(100), nullable=False, index=True)    # Int id yoki string kalit (masalan "12", "hero_title")
    field = Column(String(100), nullable=False, index=True)        # title, name, description, bio, question, answer, etc.
    lang = Column(String(20), nullable=False, index=True)          # uz, uz_cyrl, ru, en
    value = Column(Text, nullable=False)                           # Tarjima qilingan matn
    is_auto = Column(Boolean, default=False, nullable=False)       # Avtomatik NLLB/translitsiya orqali yaratilganmi
    is_verified = Column(Boolean, default=False, nullable=False)   # Admin tomonidan tekshirilgan/tahrirlanganmi (true bo'lsa avto-tarjima o'chirmaydi)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("idx_entity_field_lang", "entity_type", "entity_id", "field", "lang", unique=True),
        Index("idx_entity_lookup", "entity_type", "entity_id"),
    )
