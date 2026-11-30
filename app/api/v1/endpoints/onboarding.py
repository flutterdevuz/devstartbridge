from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole, SpecialistProfile
from app.models.project import Project, ProjectStage, ProjectStatus, RolePriority, ProjectRole
from app.models.evaluation import ProjectEvaluation
from app.schemas.onboarding import (
    RoleSelectRequest, RoleSelectResponse,
    FounderOnboardingRequest, FounderOnboardingResponse,
    SpecialistOnboardingRequest, SpecialistOnboardingResponse,
    OnboardingMetadataResponse
)
from app.schemas.project import ProjectResponse, ProjectRoleResponse
from app.schemas.evaluation import ProjectEvaluationResponse
from app.schemas.user import SpecialistProfileResponse
from app.services.ai_evaluator import AIEvaluatorService
from app.services.matching_engine import MatchingEngineService
from app.dependencies import get_current_user

router = APIRouter(prefix="/onboarding", tags=["Onboarding (Startap & Mutaxassis)"])


@router.post(
    "/role",
    response_model=RoleSelectResponse,
    summary="Rolni tanlash (Startup egasiman yoki Jamoa qidiryapman)"
)
def select_role(
    req: RoleSelectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Rolingizni tanlang:**
    - `FOUNDER`: 'Startup egasiman' -> Keyingi bosqich: Startup haqida ma'lumotlar
    - `SPECIALIST`: 'Jamoa qidiryapman' -> Keyingi bosqich: O'zingiz va ko'nikmalaringiz
    """
    current_user.role = req.role
    db.commit()
    db.refresh(current_user)

    next_step = "founder_onboarding" if req.role == UserRole.FOUNDER else "specialist_onboarding"
    role_label = "Startup egasiman" if req.role == UserRole.FOUNDER else "Jamoa qidiryapman"

    return RoleSelectResponse(
        message=f"Rol tanlandi: {role_label}",
        user_id=current_user.id,
        role=current_user.role,
        next_step=next_step
    )


@router.post(
    "/startup",
    response_model=FounderOnboardingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Startap Onboarding (Step 1/3, 2/3 va 3/3 AI tahlil)"
)
def onboard_startup(
    req: FounderOnboardingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Startap Onboarding oqimi:**
    - **Step 1/3 (Startup haqida):** Nomi, tavsifi, kategoriya (Fintech, Edtech, AI, SaaS, E-commerce, HealthTech)
    - **Step 2/3 (Auditoriya va bosqich):** Auditoriya (Talabalar, Yoshlar, OTM'lar), Bosqich slideri (G'oya, MVP, Prototip, O'sish)
    - **Step 3/3 (AI jamoani tuzadi):** 10 ballik 4 mezonli baholash, Rol-xarita va mos nomzodlar ro'yxati
    """
    project = Project(
        founder_id=current_user.id,
        title=req.title,
        tagline=f"{req.category} sohasidagi innovatsion loyiha",
        description=req.description,
        problem_statement=req.problem_statement or "Muammo: jarayonlarni avtomatlashtirish va qulaylik yaratish zarurati.",
        solution_statement=req.solution_statement or "Yechim: yagona raqamli platforma orqali xizmatlarni boshqarish.",
        category=req.category,
        categories_list=req.categories_list or [req.category],
        target_audience=req.target_audience,
        audiences_list=req.audiences_list or [req.target_audience],
        stage=req.stage,
        is_public=req.is_public if hasattr(req, "is_public") and req.is_public is not None else False,
        icon_name=req.icon_name if hasattr(req, "icon_name") and req.icon_name else "rocket_launch",
        mvp_duration_weeks=4,
        status=ProjectStatus.ACTIVE
    )
    db.add(project)
    
    # Startapper (asoschi) ism va familiyasini saqlash
    if req.first_name:
        current_user.first_name = req.first_name.strip()
    if req.last_name:
        current_user.last_name = req.last_name.strip()
    if req.first_name or req.last_name:
        parts = [p for p in [current_user.first_name, current_user.last_name] if p]
        if parts:
            current_user.full_name = " ".join(parts)

    current_user.is_onboarded = True
    db.commit()
    db.refresh(project)

    # AI 4 mezonli baholash
    stage_val = req.stage.value if hasattr(req.stage, "value") else str(req.stage)
    ai_eval = AIEvaluatorService.evaluate_project(
        title=project.title,
        description=project.description,
        category=project.category,
        target_audience=project.target_audience,
        stage=stage_val,
        problem_statement=project.problem_statement,
        solution_statement=project.solution_statement
    )
    evaluation = ProjectEvaluation(
        project_id=project.id,
        idea_uniqueness=ai_eval["idea_uniqueness"],
        problem_relevance=ai_eval["problem_relevance"],
        market_demand=ai_eval["market_demand"],
        technical_feasibility=ai_eval["technical_feasibility"],
        overall_score=ai_eval["overall_score"],
        summary_text=ai_eval["summary_text"],
        strengths=ai_eval["strengths"],
        weaknesses=ai_eval["weaknesses"],
        recommendations=ai_eval["recommendations"]
    )
    db.add(evaluation)

    # Rol-xarita shakllantirish
    generated_roles = AIEvaluatorService.generate_role_map(
        title=project.title,
        description=project.description,
        category=project.category,
        stage=stage_val
    )
    roles_objs = []
    for gr in generated_roles:
        r_obj = ProjectRole(
            project_id=project.id,
            role_name=gr["role_name"],
            priority=gr["priority"],
            experience_required=gr.get("experience_required", "1-3 yil"),
            required_skills=gr["required_skills"],
            description=gr["description"]
        )
        db.add(r_obj)
        roles_objs.append(r_obj)

    db.commit()
    db.refresh(evaluation)
    for r in roles_objs:
        db.refresh(r)

    # Top nomzodlarni hisoblash
    top_matches = MatchingEngineService.get_top_specialists_for_project(db=db, project_id=project.id, limit=5)

    return FounderOnboardingResponse(
        message="Startap muvaffaqiyatli yaratildi va AI jamoa tuzildi.",
        project=ProjectResponse.model_validate(project),
        evaluation=ProjectEvaluationResponse.model_validate(evaluation),
        roles=[ProjectRoleResponse.model_validate(r) for r in roles_objs],
        top_matches=top_matches
    )


@router.post(
    "/specialist",
    response_model=SpecialistOnboardingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Mutaxassis Onboarding (Step 1/3, 2/3 va 3/3 AI tahlil)"
)
def onboard_specialist(
    req: SpecialistOnboardingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Mutaxassis Onboarding oqimi:**
    - **Step 1/3 (O'zingiz haqida):** Ism, Familiya, Kasbingiz, Tajriba (Tajribasiz, 1 yilgacha, 1-3 yil, 3-6 yil), Ish sharoiti (Masofaviy, Ofisda, Gibrid)
    - **Step 2/3 (Ko'nikmalar):** Ko'nikmalar ro'yxati (NextJS, SQLite, LLM, React, Figma h.k.)
    - **Step 3/3 (AI tahlil qilmoqda...):** AI tavsiya xulosasi va mos kelgan startaplar (EduPay, FinTravel)
    """
    current_user.first_name = req.first_name
    current_user.last_name = req.last_name
    current_user.full_name = f"{req.first_name} {req.last_name}".strip()
    current_user.role = UserRole.SPECIALIST
    current_user.is_onboarded = True

    # Mutaxassis profilini yaratish yoki yangilash
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == current_user.id).first()
    if not profile:
        profile = SpecialistProfile(user_id=current_user.id, title_role=req.title_role)
        db.add(profile)

    profile.title_role = req.title_role
    profile.experience_level = req.experience_level
    profile.work_condition = req.work_condition
    profile.skills = req.skills
    profile.bio = req.bio or f"{req.experience_level} tajribaga ega {req.title_role} mutaxassisi."
    profile.cv_url = "/downloads/Aziz_Eshmatov_CV.pdf"
    profile.cv_filename = f"{req.first_name}_{req.last_name}_CV.pdf"

    db.commit()
    db.refresh(profile)

    # Mutaxassisga mos keluvchi startaplarni topish
    matched_startups = MatchingEngineService.get_recommendations_for_specialist(
        db=db,
        specialist_user_id=current_user.id,
        limit=5
    )

    if matched_startups:
        ai_rec_text = (
            f"AI tahlil natijasiga ko'ra, sizning {', '.join(req.skills[:3]) if req.skills else req.title_role} bo'yicha ko'nikmalaringiz "
            f"hozirda platformadagi loyihalarga juda mos keladi. "
            f"Sizga eng mos keluvchi startaplar quyida tavsiya etildi."
        )
    else:
        ai_rec_text = (
            f"AI tahlil natijasiga ko'ra, sizning {', '.join(req.skills[:3]) if req.skills else req.title_role} bo'yicha "
            f"tajribangiz yuqori baholandi. Hozirda bazada sizning sohangiz bo'yicha ochiq vakansiyali startaplar mavjud emas. "
            f"Yangi mos loyihalar qo'shilishi bilan sizga avtomatik takliflar yuboriladi."
        )

    return SpecialistOnboardingResponse(
        message="Mutaxassis profili muvaffaqiyatli saqlandi.",
        profile=SpecialistProfileResponse.model_validate(profile),
        ai_recommendation_text=ai_rec_text,
        matched_startups=matched_startups
    )


@router.get(
    "/metadata",
    response_model=OnboardingMetadataResponse,
    summary="Onboarding uchun barcha ma'lumotlar (Kategoriya, Auditoriya, Tajriba, Sharoit chipslari)"
)
def get_onboarding_metadata():
    return OnboardingMetadataResponse(
        categories=[
            "Ta'lim", "Fintech", "Savdo & E-commerce", "Qishloq xo'jaligi",
            "Tibbiyot & Sog'liq", "Ishlab chiqarish", "Qurilish",
            "Logistika & Transport", "Xizmat ko'rsatish", "Turizm & Mehmonxona",
            "Restoran & Taomlar", "Media & Ko'ngilochar", "Sun'iy intellekt (AI)",
            "IT & Dasturiy ta'minot", "Go'zallik & Salomatlik", "Sport & Fitnes",
            "Avtomobil & Servis", "GreenTech & Ekologiya", "Kiberxavfsizlik",
            "EdTech", "SaaS", "HealthTech", "Boshqa"
        ],
        audiences=[
            "Yoshlar", "Talabalar", "Ota-onalar", "OTM'lar",
            "Bank", "Shifoxona", "Kinoteatr", "Kichik biznes", "Boshqa"
        ],
        stages=[
            {"key": "IDEA", "label": "G'oya", "description": "G'oya bosqichidagi konsepsiya"},
            {"key": "MVP", "label": "MVP", "description": "Minimal ishchi mahsulot"},
            {"key": "PROTOTYPE", "label": "Prototip", "description": "Dastlabki prototip yoki demo"},
            {"key": "GROWTH", "label": "O'sish", "description": "Bozorga chiqqan va masshtablanayotgan"}
        ],
        experience_levels=[
            "Tajribasiz", "1 yilgacha", "1-3 yil", "3-6 yil", "6 yildan ortiq"
        ],
        work_conditions=[
            "Masofaviy", "Ofisda", "Gibrid"
        ]
    )
