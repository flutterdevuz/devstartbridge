from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.database import get_db
from app.models.project import Project, ProjectRole, RoleStatus, ProjectStatus
from app.models.user import SpecialistProfile, User
from app.models.invitation import Invitation
from app.models.faq import FAQItem
from app.models.team import ShowcaseTeamMember
from app.models.partner import PartnerCompany
from app.models.visit import SiteVisit
from app.services.site_settings_service import get_all_settings
from app.core.i18n import get_request_language
from app.services.translation_service import get_entity_translation
from app.schemas.stats import PlatformStatsResponse
from app.schemas.faq import FAQItemResponse
from app.schemas.team import ShowcaseTeamMemberResponse
from app.schemas.mobile import PlatformFooterInfoResponse, ContactInfo, AppDownloadInfo

router = APIRouter(prefix="/system", tags=["Tizim, Statistika va FAQ (System & Platform)"])

BASELINE_VISITS = 173


@router.get("/stats", response_model=PlatformStatsResponse, summary="Platforma statistikasi va Ticker rollari")
def get_platform_stats(db: Session = Depends(get_db)):
    total_projects = db.query(Project).count()
    active_startups = db.query(Project).filter(Project.status == ProjectStatus.ACTIVE).count()
    total_specialists = db.query(SpecialistProfile).count()
    total_partners = db.query(PartnerCompany).filter(PartnerCompany.is_active == True).count()
    filled_roles = db.query(ProjectRole).filter(ProjectRole.status == RoleStatus.FILLED).count()
    avg_score = db.query(func.avg(Invitation.match_score)).scalar() or 92.5
    total_visits = BASELINE_VISITS + db.query(SiteVisit).count()

    ticker_roles = [
        "FRONTEND DASTURCHI",
        "GRAFIK DIZAYNER",
        "LLM MUTAXASSISI",
        "BACKEND DASTURCHI",
        "PRODUCT DIZAYNER",
        "UX/UI DIZAYNER"
    ]

    return PlatformStatsResponse(
        total_projects=total_projects,
        active_startups=active_startups,
        total_specialists=total_specialists,
        total_partners=total_partners,
        filled_roles_count=filled_roles,
        average_match_score=round(float(avg_score), 1),
        total_visits=total_visits,
        ticker_roles=ticker_roles
    )


@router.post("/track-visit", summary="Saytga yangi tashrifni qayd etish va joriy sonini olish")
def track_site_visit(request: Request, db: Session = Depends(get_db)):
    """Har bir tashrifni bazada saqlaydi va bazaviy 173 dan boshlab dinamik ko'paytirib boradi."""
    client_ip = request.client.host if request.client else "127.0.0.1"
    ua = request.headers.get("user-agent", "")
    visit = SiteVisit(
        ip_address=client_ip,
        user_agent=ua[:500] if ua else None,
        path="/"
    )
    db.add(visit)
    db.commit()
    total = BASELINE_VISITS + db.query(SiteVisit).count()
    return {
        "status": "success",
        "message": "Tashrif muvaffaqiyatli qayd etildi",
        "total_visits": total
    }


@router.get("/info", response_model=PlatformFooterInfoResponse, summary="Platforma kontaktlari va ilovani yuklab olish bo'limi")
def get_system_info():
    return PlatformFooterInfoResponse(
        project_name="DevStartBridge",
        copyright_text="© 2026 DevStartBridge. Barcha huquqlar himoyalangan.",
        contacts=ContactInfo(
            email="startupbridge@gmail.com",
            phone="+998 91 234 56 78",
            support_telegram="@devstart_support"
        ),
        privacy_policy_url="/api/v1/system/privacy-policy",
        app_download=AppDownloadInfo(
            title="Ilovani yuklab olish",
            subtitle="Rolingizni tanlang — qolganini sun'iy intellekt bilan birga hal qilamiz.",
            buttons=[
                {"action": "find_team", "label": "Jamoa topish >"},
                {"action": "join_team", "label": "Jamoaga qo'shilish"}
            ],
            google_play_url="https://play.google.com/store/apps/details?id=uz.devstart.bridge",
            app_store_url="https://apps.apple.com/app/devstartbridge/id123456789"
        )
    )


@router.get("/privacy-policy", summary="Maxfiylik siyosati matni")
def get_privacy_policy():
    return {
        "title": "DevStartBridge Maxfiylik Siyosati",
        "last_updated": "2026-10-27",
        "content": (
            "DevStartBridge foydalanuvchilarning shaxsiy ma'lumotlari, startap g'oyalari "
            "va loyiha tafsilotlarining to'liq daxlsizligini kafolatlaydi. "
            "G'oya va ma'lumotlar faqat siz ruxsat bergan mutaxassislar doirasida ko'rinadi."
        )
    }


@router.get("/faqs", response_model=List[FAQItemResponse], summary="Ko'p beriladigan savollar (FAQ)")
def list_faqs(
    category: Optional[str] = Query(None),
    lang: str = Depends(get_request_language),
    db: Session = Depends(get_db)
):
    query = db.query(FAQItem).filter(FAQItem.is_active == True)
    if category:
        query = query.filter(FAQItem.category == category)
    items = query.order_by(FAQItem.order.asc()).all()

    results = []
    for f in items:
        q_loc = get_entity_translation(db, "faq_item", f.id, "question", lang, f.question)
        a_loc = get_entity_translation(db, "faq_item", f.id, "answer", lang, f.answer)
        cat_loc = get_entity_translation(db, "faq_item", f.id, "category", lang, f.category)
        results.append(FAQItemResponse(
            id=f.id,
            question=q_loc,
            answer=a_loc,
            category=cat_loc,
            order=f.order
        ))
    return results


@router.get("/team", response_model=List[ShowcaseTeamMemberResponse], summary="Platforma ko'rgazmali jamoasi va mutaxassislari")
def get_showcase_team(
    lang: str = Depends(get_request_language),
    db: Session = Depends(get_db)
):
    # 1. Avval admin panelda kiritilgan mutaxassislarni olamiz
    specialists = (
        db.query(SpecialistProfile)
        .options(joinedload(SpecialistProfile.user))
        .join(User, SpecialistProfile.user_id == User.id)
        .filter(User.is_active == True)
        .order_by(SpecialistProfile.id.desc())
        .limit(8)
        .all()
    )
    results = []
    if specialists:
        for i, s in enumerate(specialists):
            u = s.user
            results.append(ShowcaseTeamMemberResponse(
                id=s.id,
                full_name=u.full_name or "Mutaxassis",
                role_title=s.title_role or "Dasturchi",
                avatar_url=u.avatar_url or s.portfolio_url,
                bio=s.bio or u.bio,
                order=i
            ))
        return results

    # 2. Agar mutaxassislar bo'lmasa, ShowcaseTeamMember ko'rsatiladi
    members = db.query(ShowcaseTeamMember).order_by(ShowcaseTeamMember.order.asc()).all()
    for m in members:
        role_loc = get_entity_translation(db, "showcase_team_member", m.id, "role_title", lang, m.role_title)
        bio_loc = get_entity_translation(db, "showcase_team_member", m.id, "bio", lang, m.bio)
        results.append(ShowcaseTeamMemberResponse(
            id=m.id,
            full_name=m.full_name,
            role_title=role_loc,
            avatar_url=m.avatar_url,
            bio=bio_loc,
            order=m.order
        ))
    return results


@router.get("/partners", summary="Faol hamkor kompaniyalar ro'yxati (Public)")
def get_public_partners(
    lang: str = Depends(get_request_language),
    db: Session = Depends(get_db)
):
    partners = db.query(PartnerCompany).filter(PartnerCompany.is_active == True).order_by(PartnerCompany.order.asc()).all()
    results = []
    for p in partners:
        name_loc = get_entity_translation(db, "partner_company", p.id, "name", lang, p.name)
        cat_loc = get_entity_translation(db, "partner_company", p.id, "category", lang, p.category)
        desc_loc = get_entity_translation(db, "partner_company", p.id, "description", lang, p.description)
        results.append({
            "id": p.id,
            "name": name_loc,
            "category": cat_loc,
            "logo_url": p.logo_url,
            "website_url": p.website_url,
            "description": desc_loc,
            "order": p.order,
            "is_active": p.is_active
        })
    return results


@router.get("/settings", summary="Veb-saytning barcha dinamik sozlamalari (Public CMS)")
def get_public_site_settings(db: Session = Depends(get_db)):
    return get_all_settings(db)
