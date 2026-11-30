from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, SpecialistProfile
from app.models.project import Project, ProjectRole, RoleStatus
from app.models.invitation import Invitation, InvitationType, InvitationStatus
from app.models.notification import Notification
from app.schemas.project import ProjectRoleResponse
from app.schemas.team import ProjectTeamMemberResponse
from app.services.matching_engine import MatchingEngineService
from app.dependencies import get_current_user

router = APIRouter(prefix="/vacancies", tags=["Startap Vakansiyalari (Candidate & Vacancies)"])


class VacancyListItemResponse(BaseModel):
    id: int
    project_id: int
    role_name: str
    project_title: str
    project_category: str
    project_stage: str
    experience_required: str
    required_skills: List[str]
    is_bookmarked: bool = False


class ApplyVacancyRequest(BaseModel):
    message: Optional[str] = Field(None, example="Assalomu alaykum! EduPay loyihasida Frontend bo'yicha ishlashga tayyorman.")


class ApplyVacancyResponse(BaseModel):
    message: str = "Arizangiz muvaffaqiyatli yuborildi!"
    invitation_id: int
    project_title: str
    role_name: str
    status: str


class VacancyDetailResponse(BaseModel):
    id: int
    project_id: int
    role_name: str
    project_title: str
    project_stage: str
    problem_statement: Optional[str] = None
    solution_statement: Optional[str] = None
    description: Optional[str] = None
    tags: List[str] = []
    experience_required: str
    required_skills: List[str]
    current_team: List[ProjectTeamMemberResponse]
    is_bookmarked: bool = False


@router.get("", response_model=List[VacancyListItemResponse], summary="Barcha ochiq startap vakansiyalari (Qidirish va filtrlash)")
def list_vacancies(
    search: Optional[str] = Query(None, description="Rol nomi yoki startap bo'yicha qidirish"),
    category: Optional[str] = Query(None, description="Kategoriya: Barchasi, FinTech, EdTech, Health"),
    db: Session = Depends(get_db)
):
    """
    **Nomzodlar uchun vakansiyalar qidiruv lentasi (Candidate Search):**
    - Filtrlash: Barchasi, FinTech, EdTech, HealthTech va h.k.
    - Bo'sh bo'lsa: `E'lonlar topilmadi` holati qaytadi.
    """
    query = db.query(ProjectRole).join(Project).filter(
        ProjectRole.status == RoleStatus.VACANT,
        Project.is_public == True
    )

    if category and category.lower() != "barchasi":
        query = query.filter(
            (Project.category.ilike(f"%{category}%")) |
            (Project.categories_list.contains([category]))
        )

    if search:
        query = query.filter(
            (ProjectRole.role_name.ilike(f"%{search}%")) |
            (Project.title.ilike(f"%{search}%"))
        )

    roles = query.all()

    results = []
    for r in roles:
        results.append(VacancyListItemResponse(
            id=r.id,
            project_id=r.project_id,
            role_name=r.role_name,
            project_title=r.project.title,
            project_category=r.project.category,
            project_stage=r.project.stage.value,
            experience_required=r.experience_required or "1-3 yil",
            required_skills=r.required_skills or []
        ))
    return results


@router.get("/{vacancy_id}", response_model=VacancyDetailResponse, summary="Vakansiya batafsil sahifasi (Muammo, Yechim, Mavjud jamoa)")
def get_vacancy_detail(vacancy_id: int, db: Session = Depends(get_db)):
    """
    **Vakansiya sahifasi (Frontend dasturchi - EduPay):**
    - Muammo va yechim bayoni
    - Mavjud jamoa a'zolari (Jahongir Q. - CEO, Baxtiyor E. - Backend)
    - Ariza yuborish tugmasi
    """
    role = db.query(ProjectRole).filter(ProjectRole.id == vacancy_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vakansiya topilmadi.")

    project = role.project

    # Mavjud jamoa
    team = []
    if project.founder:
        team.append(ProjectTeamMemberResponse(
            user_id=project.founder.id,
            full_name=project.founder.full_name,
            role_title="CEO",
            avatar_url=project.founder.avatar_url,
            is_founder=True,
            skills=[]
        ))

    filled_roles = db.query(ProjectRole).filter(
        ProjectRole.project_id == project.id,
        ProjectRole.assigned_specialist_id.isnot(None)
    ).all()

    for fr in filled_roles:
        if fr.assigned_specialist:
            team.append(ProjectTeamMemberResponse(
                user_id=fr.assigned_specialist.id,
                full_name=fr.assigned_specialist.full_name,
                role_title=fr.role_name,
                avatar_url=fr.assigned_specialist.avatar_url,
                is_founder=False,
                skills=fr.assigned_specialist.specialist_profile.skills if fr.assigned_specialist.specialist_profile else []
            ))

    tags = list(set([project.category] + (project.categories_list or [])))

    return VacancyDetailResponse(
        id=role.id,
        project_id=project.id,
        role_name=role.role_name,
        project_title=project.title,
        project_stage=project.stage.value,
        problem_statement=project.problem_statement or "Muammo: jarayonlarni avtomatlashtirish.",
        solution_statement=project.solution_statement or "Yechim: yagona raqamli boshqaruv platformasi.",
        description=project.description,
        tags=tags,
        experience_required=role.experience_required or "1-3 yil",
        required_skills=role.required_skills or [],
        current_team=team
    )


@router.post("/{vacancy_id}/apply", response_model=ApplyVacancyResponse, summary="Vakansiyaga ariza topshirish ('Ariza yuborish' + AI matni)")
def apply_to_vacancy(
    vacancy_id: int,
    req: ApplyVacancyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    role = db.query(ProjectRole).filter(ProjectRole.id == vacancy_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vakansiya topilmadi.")

    project = role.project

    # Dublikat ariza tekshiruvi: bir xil vakansiyaga qayta ariza yuborishni oldini olish
    existing_inv = db.query(Invitation).filter(
        Invitation.project_role_id == role.id,
        Invitation.sender_id == current_user.id,
        Invitation.status.in_([InvitationStatus.PENDING, InvitationStatus.ACCEPTED])
    ).first()
    if existing_inv:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Siz allaqachon ushbu vakansiyaga ariza yuborgansiz."
        )

    # Moslik foizini hisoblash
    spec_profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == current_user.id).first()
    match_score = 85.0
    match_reasons = ["Nomzod profili ushbu rolni to'liq qamrab oladi"]

    if spec_profile:
        calc = MatchingEngineService.calculate_match(
            role_name=role.role_name,
            required_skills=role.required_skills or [],
            specialist_title=spec_profile.title_role,
            specialist_skills=spec_profile.skills or [],
            experience_years=spec_profile.experience_years,
            availability=spec_profile.availability_status
        )
        match_score = calc["match_percentage"]
        match_reasons = calc["reasons"]

    invitation = Invitation(
        project_id=project.id,
        project_role_id=role.id,
        sender_id=current_user.id,
        recipient_id=project.founder_id,
        type=InvitationType.SPECIALIST_APPLICATION,
        status=InvitationStatus.PENDING,
        match_score=match_score,
        match_reasons=match_reasons,
        message=req.message or f"Assalomu alaykum! {project.title} loyihasida {role.role_name} roliga ariza topshirmoqdaman."
    )
    db.add(invitation)

    # Startap asoschisiga bildirishnoma yuborish
    founder_notif = Notification(
        user_id=project.founder_id,
        title=f"{current_user.full_name} yangi ariza yubordi!",
        subtitle=f"{project.title} • {role.role_name}",
        message=f"Nomzod '{role.role_name}' vakansiyasiga ariza topshirdi: \"{(req.message or '')[:90]}\"",
        is_read=False,
        has_action=True,
        action_url=f"/invitations/{invitation.id}"
    )
    db.add(founder_notif)

    db.commit()
    db.refresh(invitation)

    return ApplyVacancyResponse(
        message="Arizangiz startap asoschisiga muvaffaqiyatli yuborildi!",
        invitation_id=invitation.id,
        project_title=project.title,
        role_name=role.role_name,
        status=invitation.status.value
    )
