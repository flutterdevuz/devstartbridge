from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, SpecialistProfile, AvailabilityStatus, UserRole
from app.models.project import Project
from app.models.invitation import Invitation, InvitationType, InvitationStatus
from app.schemas.user import SpecialistProfileResponse, SpecialistProfileUpdate
from app.dependencies import get_current_user, get_current_active_specialist, get_current_active_founder

router = APIRouter(prefix="/specialists", tags=["Mutaxassislar va Nomzodlar (Startuper & Candidates)"])


class CandidateListItemResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    avatar_url: Optional[str] = None
    title_role: str
    experience_level: str
    experience_years: float
    work_condition: str
    skills: List[str]
    is_bookmarked: bool = False


class CandidateDetailResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    avatar_url: Optional[str] = None
    title_role: str
    experience_level: str
    experience_years: float
    work_condition: str
    skills: List[str]
    bio: Optional[str] = None
    cv_url: Optional[str] = None
    cv_filename: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    rating: float
    completed_projects_count: int
    is_bookmarked: bool = False


class ContactCandidateRequest(BaseModel):
    project_id: int
    message: Optional[str] = Field(None, example="Salom! Sizni EduPay loyihamizda dizayner sifatida ko'rishdan mamnun bo'lardik.")


class ContactCandidateResponse(BaseModel):
    message: str = "Taklif muvaffaqiyatli yuborildi!"
    invitation_id: int
    recipient_name: str
    status: str


@router.get("", response_model=List[CandidateListItemResponse], summary="Mutaxassislarni qidirish va filtrlash (Startuper Search)")
def search_specialists(
    role_chip: Optional[str] = Query(None, description="Filtr chip: Barchasi, UX dizayner, Mobil dasturchi, Frontend, Backend"),
    search: Optional[str] = Query(None, description="Ism yoki ko'nikma bo'yicha qidirish"),
    db: Session = Depends(get_db)
):
    """
    **Startap asoschisi uchun nomzodlarni qidirish lentasi:**
    - Filter chips: Barchasi, UX dizayner, Mobil dasturchi, Frontend, Backend
    - Kartochkalarda: Ism, Kasb, Tajriba (1-3 yil), Ko'nikmalar chipslari
    """
    WEBSITE_TEAM_PATTERNS = [
        "muhammadsodiq",
        "baxtiyor",
        "tuxtabayeva",
        "sardor ergashev",
        "aziz qosimov",
        "alisher karimov",
        "aziz eshmatov",
        "dilnoza rahimova",
        "malika saidova",
    ]

    query = db.query(SpecialistProfile).join(User).filter(
        User.is_active == True,
        User.role == UserRole.SPECIALIST
    )

    for pattern in WEBSITE_TEAM_PATTERNS:
        query = query.filter(~User.full_name.ilike(f"%{pattern}%"))

    if role_chip and role_chip.lower() != "barchasi":
        query = query.filter(SpecialistProfile.title_role.ilike(f"%{role_chip}%"))

    if search:
        query = query.filter(
            (User.full_name.ilike(f"%{search}%")) |
            (SpecialistProfile.title_role.ilike(f"%{search}%"))
        )

    profiles = query.all()
    results = []

    for p in profiles:
        results.append(CandidateListItemResponse(
            id=p.id,
            user_id=p.user_id,
            full_name=p.user.full_name,
            avatar_url=p.user.avatar_url,
            title_role=p.title_role,
            experience_level=p.experience_level or "1-3 yil",
            experience_years=p.experience_years,
            work_condition=p.work_condition or "Masofaviy",
            skills=p.skills or []
        ))
    return results


@router.get("/{specialist_id}", response_model=CandidateDetailResponse, summary="Nomzod profili batafsil (Kandidat Page)")
def get_candidate_profile(specialist_id: int, db: Session = Depends(get_db)):
    """
    **Kandidat sahifasi (Sardor Ergashev - Product designer • 5+ yil):**
    - 'Murojaat qilish' asosiy tugmasi
    - Ko'nikmalar (Product design, UX Research, User Testing, Figma)
    - Tavsif
    - Rezyume (PDF yuklab olish: Aziz_Eshmatov_CV.pdf)
    """
    p = db.query(SpecialistProfile).filter(SpecialistProfile.id == specialist_id).first()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nomzod topilmadi.")

    return CandidateDetailResponse(
        id=p.id,
        user_id=p.user_id,
        full_name=p.user.full_name,
        avatar_url=p.user.avatar_url,
        title_role=p.title_role,
        experience_level=p.experience_level or "1-3 yil",
        experience_years=p.experience_years,
        work_condition=p.work_condition or "Masofaviy",
        skills=p.skills or [],
        bio=p.bio or p.user.bio,
        cv_url=p.cv_url or "/downloads/Aziz_Eshmatov_CV.pdf",
        cv_filename=p.cv_filename or "Aziz_Eshmatov_CV.pdf",
        portfolio_url=p.portfolio_url,
        github_url=p.github_url,
        rating=p.rating,
        completed_projects_count=p.completed_projects_count
    )


@router.post("/{specialist_id}/contact", response_model=ContactCandidateResponse, summary="Nomzodga taklif yuborish ('Murojaat qilish')")
def contact_candidate(
    specialist_id: int,
    req: ContactCandidateRequest,
    current_user: User = Depends(get_current_active_founder),
    db: Session = Depends(get_db)
):
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.id == specialist_id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nomzod topilmadi.")

    project = db.query(Project).filter(Project.id == req.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")

    invite = Invitation(
        project_id=project.id,
        sender_id=current_user.id,
        recipient_id=profile.user_id,
        type=InvitationType.FOUNDER_INVITATION,
        status=InvitationStatus.PENDING,
        match_score=94.0,
        match_reasons=["Asoschi tomonidan to'g'ridan-to'g'ri taklif yuborildi"],
        message=req.message or f"Salom! '{project.title}' loyihamizga taklif qilamiz."
    )
    db.add(invite)
    db.commit()
    db.refresh(invite)

    return ContactCandidateResponse(
        message=f"{profile.user.full_name} ga taklifingiz muvaffaqiyatli yuborildi!",
        invitation_id=invite.id,
        recipient_name=profile.user.full_name,
        status=invite.status.value
    )


@router.put("/me/profile", response_model=SpecialistProfileResponse, summary="O'z mutaxassis profilini yangilash")
def update_my_profile(
    profile_in: SpecialistProfileUpdate,
    current_user: User = Depends(get_current_active_specialist),
    db: Session = Depends(get_db)
):
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == current_user.id).first()
    if not profile:
        profile = SpecialistProfile(user_id=current_user.id, title_role="Mutaxassis")
        db.add(profile)

    update_data = profile_in.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(profile, k, v)

    db.commit()
    db.refresh(profile)
    return profile
