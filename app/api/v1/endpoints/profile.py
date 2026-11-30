from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, SpecialistProfile, UserRole
from app.dependencies import get_current_user

router = APIRouter(prefix="/profile", tags=["Profil va Sozlamalar (Profile & Settings)"])


# --- Sxemalar ---

class ProfileResponse(BaseModel):
    id: int
    full_name: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: UserRole
    initials: str
    avatar_url: Optional[str] = None
    title_role: Optional[str] = None
    experience_level: Optional[str] = None
    work_condition: Optional[str] = None
    skills: List[str] = []
    bio: Optional[str] = None
    cv_url: Optional[str] = None
    cv_filename: Optional[str] = None
    daily_ai_queries_left: int = 5
    language: str = "uz"


class UpdateProfileRequest(BaseModel):
    first_name: Optional[str] = Field(None, example="Aziz")
    last_name: Optional[str] = Field(None, example="Qosimov")
    language: Optional[str] = Field(None, example="uz", description="Tanlangan til: uz, uz_cyrl, ru, en")
    title_role: Optional[str] = Field(None, example="Frontend dasturchi")
    tavsif: Optional[str] = Field(None, example="1 yildan ortiq tajribaga ega frontend dasturchiman...")
    tajriba: Optional[str] = Field(None, example="1 yilgacha", description="Tajribasiz, 1 yilgacha, 1-3 yil, 3-6 yil, 6 yildan ortiq")
    ish_shakli: Optional[str] = Field(None, example="Masofaviy", description="Masofaviy, Ofisda, Gibrid")
    skills: Optional[List[str]] = Field(None, example=["No-code", "HTML", "SQLite", "NextJS", "ReactJS", "Bun", "npm"])


class UploadAvatarRequest(BaseModel):
    avatar_url: str = Field(..., example="/uploads/avatars/user_1.png")


class UploadResumeRequest(BaseModel):
    cv_url: str = Field(..., example="/downloads/Aziz_Qosimov_CV.pdf")
    cv_filename: str = Field(..., example="Aziz_Qosimov_CV.pdf")


# --- Marshrutlar ---

@router.get(
    "/me",
    response_model=ProfileResponse,
    summary="Joriy foydalanuvchi profil ma'lumotlari ('Profil' ekrani)"
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Profil ekrani:**
    - Ism-sharif (Sardor Ergashev / Aziz Qosimov)
    - Initsiallar ("SE" avatar)
    - Kasb va tajriba ("Frontend dasturchi • 1+ yil")
    - Ko'nikmalar chipslari: No-code, HTML, SQLite, NextJS, ReactJS, Bun, npm
    - Tavsif (Bio)
    - Rezyume yuklab olish fayli
    """
    # Initsiallar
    parts = (current_user.full_name or "").strip().split()
    if len(parts) >= 2:
        initials = f"{parts[0][0]}{parts[1][0]}".upper()
    elif len(parts) == 1 and len(parts[0]) > 0:
        initials = parts[0][:2].upper()
    else:
        initials = "US"

    prof = current_user.specialist_profile

    return ProfileResponse(
        id=current_user.id,
        full_name=current_user.full_name,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        email=current_user.email,
        phone=current_user.phone,
        role=current_user.role,
        initials=initials,
        avatar_url=current_user.avatar_url,
        title_role=prof.title_role if prof else ("Startup asoschisi" if current_user.role == UserRole.FOUNDER else None),
        experience_level=prof.experience_level if prof else None,
        work_condition=prof.work_condition if prof else None,
        skills=prof.skills if (prof and prof.skills) else [],
        bio=prof.bio if prof and prof.bio else current_user.bio,
        cv_url=prof.cv_url if prof else None,
        cv_filename=prof.cv_filename if prof else "Rezyume.pdf",
        daily_ai_queries_left=current_user.daily_ai_queries_left or 5,
        language=getattr(current_user, "language", "uz") or "uz"
    )


@router.put(
    "/me",
    response_model=ProfileResponse,
    summary="Profil ma'lumotlarini tahrirlash ('Shaxsiy ma'lumotlar' saqlash)"
)
def update_my_profile(
    req: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Shaxsiy ma'lumotlar ekrani:**
    - Ism, Familiya
    - Kasbingiz (Lavozim)
    - Tavsif (Haqida)
    - Tajriba chipslari (Tajribasiz, 1 yilgacha, 1-3 yil, 3-6 yil, 6 yildan ortiq)
    - Ish shakli (Masofaviy, Ofisda, Gibrid)
    - 'Saqlash ✔' tugmasi
    """
    if req.first_name is not None:
        current_user.first_name = req.first_name
    if req.last_name is not None:
        current_user.last_name = req.last_name
    
    if req.first_name or req.last_name:
        fname = current_user.first_name or ""
        lname = current_user.last_name or ""
        current_user.full_name = f"{fname} {lname}".strip() or current_user.full_name

    if req.tavsif is not None:
        current_user.bio = req.tavsif

    if req.language is not None and req.language in ["uz", "uz_cyrl", "ru", "en"]:
        current_user.language = req.language

    prof = current_user.specialist_profile
    if not prof and (req.title_role or req.tajriba or req.skills or req.ish_shakli):
        prof = SpecialistProfile(
            user_id=current_user.id,
            title_role=req.title_role or "Mutaxassis",
            experience_level=req.tajriba or "1 yilgacha",
            work_condition=req.ish_shakli or "Masofaviy",
            skills=req.skills or [],
            bio=req.tavsif
        )
        db.add(prof)
    elif prof:
        if req.title_role is not None:
            prof.title_role = req.title_role
        if req.tajriba is not None:
            prof.experience_level = req.tajriba
        if req.ish_shakli is not None:
            prof.work_condition = req.ish_shakli
        if req.skills is not None:
            prof.skills = req.skills
        if req.tavsif is not None:
            prof.bio = req.tavsif

    db.commit()
    db.refresh(current_user)
    return get_my_profile(current_user=current_user, db=db)


class UpdateLanguageRequest(BaseModel):
    language: str = Field(..., example="uz", description="Tanlangan til: uz, uz_cyrl, ru, en")


@router.put("/language", summary="Foydalanuvchi profil tilini yangilash")
def update_profile_language(
    req: UpdateLanguageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    valid_langs = ["uz", "uz_cyrl", "ru", "en"]
    if req.language.lower() not in valid_langs:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Qo'llab-quvvatlanmaydigan til kodi. Ruxsat etilgan: {', '.join(valid_langs)}"
        )
    current_user.language = req.language.lower()
    db.commit()
    return {"message": "Til muvaffaqiyatli saqlandi", "language": current_user.language}


@router.post(
    "/avatar",
    summary="Avatar rasmini yuklash ('Yuklash' popover)"
)
def upload_avatar(
    req: UploadAvatarRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_user.avatar_url = req.avatar_url
    db.commit()
    return {"message": "Avatar muvaffaqiyatli yuklandi.", "avatar_url": current_user.avatar_url}


@router.delete(
    "/avatar",
    summary="Avatar rasmini o'chirish ('O'chirish' popover)"
)
def delete_avatar(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_user.avatar_url = None
    db.commit()
    return {"message": "Avatar o'chirildi."}


@router.post(
    "/resume",
    summary="Rezyume faylini yuklash/yangilash ('Rezyume' kartochkasi)"
)
def upload_resume(
    req: UploadResumeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    prof = current_user.specialist_profile
    if not prof:
        prof = SpecialistProfile(user_id=current_user.id, title_role="Mutaxassis")
        db.add(prof)

    prof.cv_url = req.cv_url
    prof.cv_filename = req.cv_filename
    db.commit()
    return {"message": "Rezyume muvaffaqiyatli saqlandi.", "cv_url": prof.cv_url, "cv_filename": prof.cv_filename}


@router.delete(
    "/account",
    summary="Hisobni o'chirish ('Sozlamalar -> Hisobni o'chirish')"
)
def delete_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.delete(current_user)
    db.commit()
    return {"message": "Hisobingiz muvaffaqiyatli o'chirildi."}
