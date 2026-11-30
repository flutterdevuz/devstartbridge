from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Header
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, SpecialistProfile
from app.models.project import Project, ProjectRole
from app.models.evaluation import ProjectEvaluation
from app.schemas.evaluation import ProjectEvaluationResponse
from app.services.analytics_service import AnalyticsService
from app.services.translation_service import translation_service
from app.dependencies import get_current_user, get_current_active_founder

router = APIRouter(prefix="/ai", tags=["Sun'iy Intellekt va Real Tahlil (AI Engine)"])


class GeneratePitchRequest(BaseModel):
    project_id: int
    role_name: Optional[str] = "Frontend dasturchi"


class GeneratePitchResponse(BaseModel):
    pitch_text: str


@router.get(
    "/startup-analysis",
    summary="Startap egasi uchun real ma'lumotlarga asoslangan tahlil"
)
def get_startup_analysis(
    project_id: Optional[int] = Query(None, description="Loyiha ID si (ixtiyoriy, berilmasa eng so'nggisi olinadi)"),
    lang: str = Query("uz", description="Til: uz, uz_cyrl, ru, en"),
    accept_language: Optional[str] = Header(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Startap egasi uchun:
    - Profil to'liqlik bahosi
    - Faol ko'rsatkichlar (ko'rishlar, arizalar, jamoa, ochiq vakansiyalar)
    - Bazadagi real mutaxassislarning vakansiyalarga mosligi
    - Hallucination-free AI xulosasi
    - Foydalanuvchi faqat O'Z loyihasini ko'ra oladi!
    """
    target_lang = lang or accept_language or "uz"

    # Loyihani qidirish
    query = db.query(Project).filter(Project.founder_id == current_user.id)
    if project_id:
        query = query.filter(Project.id == project_id)
    project = query.order_by(Project.created_at.desc()).first()

    if not project:
        return {
            "status": "NOT_FOUND",
            "message": "Sizda hali yaratilgan startap loyihasi yo'q. Avval loyiha yarating.",
            "is_profile_complete": False,
            "metrics": None,
            "ai_analysis": None
        }

    # Tahlil
    result = AnalyticsService.analyze_startup(db, project)

    # Agar tili boshqa bo'lsa va ai_analysis mavjud bo'lsa, xulosalarni tarjima qilish
    if target_lang != "uz" and result.get("ai_analysis"):
        ai = result["ai_analysis"]
        if "summary" in ai:
            ai["summary"] = translation_service.translate_text(ai["summary"], target_lang, source_lang="uz")
        if "strengths" in ai and isinstance(ai["strengths"], list):
            ai["strengths"] = [translation_service.translate_text(s, target_lang, source_lang="uz") for s in ai["strengths"]]
        if "weaknesses" in ai and isinstance(ai["weaknesses"], list):
            ai["weaknesses"] = [translation_service.translate_text(w, target_lang, source_lang="uz") for w in ai["weaknesses"]]
        if "recommendations" in ai and isinstance(ai["recommendations"], list):
            ai["recommendations"] = [translation_service.translate_text(r, target_lang, source_lang="uz") for r in ai["recommendations"]]

    return result


@router.get(
    "/candidate-analysis",
    summary="Nomzod (Specialist) uchun real bozor tahlili"
)
def get_candidate_analysis(
    lang: str = Query("uz", description="Til: uz, uz_cyrl, ru, en"),
    accept_language: Optional[str] = Header(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Nomzod uchun:
    - Profil to'liqligi
    - Ko'nikmalarning bazadagi haqiqiy vakansiyalarga mos kelish foizi (skill overlap)
    - Mos startaplar
    - Bozorda talab qilinayotgan, lekin nomzodda yo'q ko'nikmalar
    - Hallucination-free AI sharhi
    - Foydalanuvchi faqat O'Z tahlilini ko'ra oladi!
    """
    target_lang = lang or accept_language or "uz"

    result = AnalyticsService.analyze_candidate(db, current_user)

    if target_lang != "uz" and result.get("ai_analysis"):
        ai = result["ai_analysis"]
        if "summary" in ai:
            ai["summary"] = translation_service.translate_text(ai["summary"], target_lang, source_lang="uz")
        if "strengths" in ai and isinstance(ai["strengths"], list):
            ai["strengths"] = [translation_service.translate_text(s, target_lang, source_lang="uz") for s in ai["strengths"]]
        if "weaknesses" in ai and isinstance(ai["weaknesses"], list):
            ai["weaknesses"] = [translation_service.translate_text(w, target_lang, source_lang="uz") for w in ai["weaknesses"]]
        if "recommendations" in ai and isinstance(ai["recommendations"], list):
            ai["recommendations"] = [translation_service.translate_text(r, target_lang, source_lang="uz") for r in ai["recommendations"]]

    return result


@router.post(
    "/re-analyze",
    summary="Qayta tahlil qilish (yangilangan profil ko'rsatkichlari bo'yicha)"
)
def re_analyze_profile(
    role: str = Query("candidate", description="'candidate' yoki 'startup'"),
    project_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Keshni aylanib o'tib, bazadagi yangi o'zgarishlar asosida qayta hisoblash.
    """
    if role == "startup":
        query = db.query(Project).filter(Project.founder_id == current_user.id)
        if project_id:
            query = query.filter(Project.id == project_id)
        project = query.order_by(Project.created_at.desc()).first()
        if not project:
            raise HTTPException(status_code=404, detail="Loyiha topilmadi.")
        return AnalyticsService.analyze_startup(db, project)
    else:
        return AnalyticsService.analyze_candidate(db, current_user)


@router.post(
    "/generate-pitch",
    response_model=GeneratePitchResponse,
    summary="✨ AI matnini kiritish (Ariza topshirish uchun tayyor matn shakllantirish)"
)
def generate_ai_pitch(
    req: GeneratePitchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == req.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")

    profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == current_user.id).first()
    skills = profile.skills if profile else []
    role_title = profile.title_role if profile else req.role_name

    skills_str = ", ".join(skills) if skills else "zamonaviy texnologiyalar"
    pitch = (
        f"Assalomu alaykum! Men {current_user.full_name}, {role_title} sifatida "
        f"'{project.title}' loyihangizdagi ochiq vakansiyaga qiziqish bildirmoqdaman. "
        f"Mening asosiy ko'nikmalarim: {skills_str}. "
        f"Loyihangizdagi vazifalarni samarali amalga oshirishga va jamoaga hissa qo'shishga tayyorman."
    )
    return GeneratePitchResponse(pitch_text=pitch)


@router.get(
    "/skills-recommendation",
    summary="AI Tavsiya: 'Qo'shimcha o'rganish uchun kuchli ko'nikmalar' banneri"
)
def get_skills_recommendation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == current_user.id).first()
    metrics = AnalyticsService.calculate_candidate_metrics(db, current_user, profile)
    missing = [m["skill"] for m in metrics.get("missing_market_skills", [])]
    return {
        "current_skills": profile.skills if profile else [],
        "recommended_skills": missing if missing else ["Docker", "TypeScript", "CI/CD"]
    }
