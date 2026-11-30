import os
import sys

# Backend yo'lini qo'shish
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, Base, engine
from app.models.project import Project, ProjectRole
from app.models.partner import PartnerCompany
from app.models.faq import FAQItem
from app.models.team import ShowcaseTeamMember
from app.models.user import SpecialistProfile
from app.models.language import Language
from app.services.translation_service import sync_entity_translations


def seed_languages(db):
    """4 ta rasmiy tilni ta'minlash."""
    langs = [
        {"code": "uz", "name": "O'zbekcha", "native_name": "O'zbekcha", "is_active": True, "is_default": True, "sort_order": 1},
        {"code": "uz_cyrl", "name": "O'zbekcha (kirill)", "native_name": "Ўзбекча", "is_active": True, "is_default": False, "sort_order": 2},
        {"code": "ru", "name": "Ruscha", "native_name": "Русский", "is_active": True, "is_default": False, "sort_order": 3},
        {"code": "en", "name": "Inglizcha", "native_name": "English", "is_active": True, "is_default": False, "sort_order": 4},
    ]
    for item in langs:
        existing = db.query(Language).filter(Language.code == item["code"]).first()
        if not existing:
            db.add(Language(**item))
        else:
            existing.name = item["name"]
            existing.native_name = item["native_name"]
            existing.is_active = item["is_active"]
            existing.is_default = item["is_default"]
            existing.sort_order = item["sort_order"]
    db.commit()
    print("4 ta rasmiy til (uz, uz_cyrl, ru, en) bazada tayyorlandi.")


def translate_all_entities():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_languages(db)

        # 1. Hamkor kompaniyalar
        partners = db.query(PartnerCompany).all()
        print(f"\n[1/5] Hamkor kompaniyalarni tarjima qilish ({len(partners)} ta)...")
        for p in partners:
            sync_entity_translations(db, "partner_company", p.id, "name", "uz", p.name)
            if p.category:
                sync_entity_translations(db, "partner_company", p.id, "category", "uz", p.category)
            if p.description:
                sync_entity_translations(db, "partner_company", p.id, "description", "uz", p.description)
            print(f"  ✓ {p.name} tarjima qilindi.")

        # 2. FAQ savollari
        faqs = db.query(FAQItem).all()
        print(f"\n[2/5] FAQ savollarini tarjima qilish ({len(faqs)} ta)...")
        for f in faqs:
            sync_entity_translations(db, "faq_item", f.id, "question", "uz", f.question)
            sync_entity_translations(db, "faq_item", f.id, "answer", "uz", f.answer)
            if f.category:
                sync_entity_translations(db, "faq_item", f.id, "category", "uz", f.category)
            print(f"  ✓ FAQ #{f.id} tarjima qilindi.")

        # 3. Jamoa a'zolari
        team = db.query(ShowcaseTeamMember).all()
        print(f"\n[3/5] Ko'rgazmali jamoani tarjima qilish ({len(team)} ta)...")
        for m in team:
            sync_entity_translations(db, "showcase_team_member", m.id, "role_title", "uz", m.role_title)
            if m.bio:
                sync_entity_translations(db, "showcase_team_member", m.id, "bio", "uz", m.bio)
            print(f"  ✓ Jamoa #{m.id} ({m.full_name}) tarjima qilindi.")

        # 4. Loyihalar (Startaplar)
        projects = db.query(Project).all()
        print(f"\n[4/5] Startap loyihalarini tarjima qilish ({len(projects)} ta)...")
        for prj in projects:
            sync_entity_translations(db, "project", prj.id, "title", "uz", prj.title)
            if prj.tagline:
                sync_entity_translations(db, "project", prj.id, "tagline", "uz", prj.tagline)
            if prj.description:
                sync_entity_translations(db, "project", prj.id, "description", "uz", prj.description)
            if prj.category:
                sync_entity_translations(db, "project", prj.id, "category", "uz", prj.category)
            print(f"  ✓ Loyiha '{prj.title}' tarjima qilindi.")

        # 5. Mutaxassislar
        specialists = db.query(SpecialistProfile).all()
        print(f"\n[5/5] Mutaxassis profillarini tarjima qilish ({len(specialists)} ta)...")
        for sp in specialists:
            if sp.title_role:
                sync_entity_translations(db, "specialist_profile", sp.id, "title_role", "uz", sp.title_role)
            if sp.work_condition:
                sync_entity_translations(db, "specialist_profile", sp.id, "work_condition", "uz", sp.work_condition)
            if sp.bio:
                sync_entity_translations(db, "specialist_profile", sp.id, "bio", "uz", sp.bio)
            print(f"  ✓ Mutaxassis #{sp.id} tarjima qilindi.")

        print("\nBarcha ma'lumotlar 4 ta tilga (uz, uz_cyrl, ru, en) muvaffaqiyatli tarjima qilindi!")
    finally:
        db.close()


if __name__ == "__main__":
    translate_all_entities()
