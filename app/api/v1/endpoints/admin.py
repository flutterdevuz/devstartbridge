import os
import re
import io
import csv
import time
import uuid
import shutil
import json
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Request, Header, BackgroundTasks
from fastapi.responses import Response, JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import func, or_

from app.config import settings
from app.database import get_db, engine
from app.models.user import User, SpecialistProfile, UserRole, AvailabilityStatus
from app.models.faq import FAQItem
from app.models.project import Project, ProjectStatus, ProjectStage, ProjectRole, RoleStatus
from app.models.contract import DigitalContract, ContractStatus, ContractPaymentType
from app.models.invitation import Invitation
from app.models.partner import PartnerCompany
from app.models.visit import SiteVisit
from app.models.audit import AuditLog
from app.models.moderation import UserReport, BlockedUser
from app.models.notification import Notification
from app.models.bookmark import Bookmark
from app.models.chat import ChatChannel, ChatMessage
from app.models.ai_assistant import AIAssistantSession, AIAssistantMessage
from app.models.resource import ProjectResource
from app.models.evaluation import ProjectEvaluation
from app.models.mentor import MentorProfile, MentorshipSession, MentorActionItem, StartupEvaluation
from app.services.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_access_token
)
from app.services.site_settings_service import (
    get_all_settings,
    save_all_settings,
    save_section_settings,
    reset_to_defaults
)
from app.services.translation_service import (
    get_all_translations_for_entity,
    sync_entity_translations
)


def _bg_sync_faq_translations(faq_id: int, question: str, answer: str, category: Optional[str] = None):
    from app.database import SessionLocal
    s = SessionLocal()
    try:
        sync_entity_translations(s, "faq_item", faq_id, "question", "uz", question)
        sync_entity_translations(s, "faq_item", faq_id, "answer", "uz", answer)
        if category:
            sync_entity_translations(s, "faq_item", faq_id, "category", "uz", category)
    except Exception as e:
        print(f"Error syncing FAQ translations in bg: {e}")
    finally:
        s.close()


def _bg_sync_partner_translations(partner_id: int, name: str, category: Optional[str] = None, description: Optional[str] = None):
    from app.database import SessionLocal
    s = SessionLocal()
    try:
        sync_entity_translations(s, "partner_company", partner_id, "name", "uz", name)
        if category:
            sync_entity_translations(s, "partner_company", partner_id, "category", "uz", category)
        if description:
            sync_entity_translations(s, "partner_company", partner_id, "description", "uz", description)
    except Exception as e:
        print(f"Error syncing Partner translations in bg: {e}")
    finally:
        s.close()


router = APIRouter(prefix="/admin", tags=["Boshqaruv Paneli (Admin Panel)"])


# ==============================================================================
# SCHEMAS
# ==============================================================================
class SpecialistCreateRequest(BaseModel):
    full_name: str = Field(..., description="Ism va familiya (masalan, Aziz Eshmatov)")
    title_role: str = Field(..., description="Dasturchi yo'nalishi (masalan, Frontend dasturchi, Mobile dasturchi)")
    experience_level: str = Field("1-3 yil", description="Tajriba darajasi (masalan, 1-3 yil, 3-5 yil, Senior)")
    avatar_url: Optional[str] = Field(None, description="Profil rasmi URL manzili")
    skills: List[str] = Field(default_factory=list, description="Ko'nikmalar ro'yxati (masalan, ['React', 'NextJS'])")
    phone: Optional[str] = Field(None, description="Telefon raqami")
    email: Optional[str] = Field(None, description="Email manzili")
    bio: Optional[str] = Field(None, description="Qisqacha ma'lumot")
    work_condition: str = Field("Masofaviy", description="Ish sharoiti: Masofaviy, Ofisda, Gibrid")
    hourly_rate: Optional[float] = Field(None, description="Soatbay to'lov (USD yoki UZS)")
    portfolio_url: Optional[str] = Field(None, description="Portfolio havolasi")
    github_url: Optional[str] = Field(None, description="GitHub havolasi")
    availability_status: str = Field("AVAILABLE", description="AVAILABLE, BUSY, OPEN_TO_OFFERS")
    password: Optional[str] = Field(None, description="Mentor panelga kirish uchun 4 xonali PIN/parol")


class SpecialistUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    title_role: Optional[str] = None
    experience_level: Optional[str] = None
    avatar_url: Optional[str] = None
    skills: Optional[List[str]] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    bio: Optional[str] = None
    work_condition: Optional[str] = None
    hourly_rate: Optional[float] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    availability_status: Optional[str] = None
    password: Optional[str] = Field(None, description="Yangi 4 xonali PIN")


class SpecialistAdminResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    title_role: str
    experience_level: str
    avatar_url: Optional[str] = None
    skills: List[str] = []
    phone: Optional[str] = None
    email: Optional[str] = None
    bio: Optional[str] = None
    work_condition: str
    hourly_rate: Optional[float] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    rating: float = 5.0
    availability_status: str
    created_at: Optional[str] = None


class FAQCreateRequest(BaseModel):
    question: str = Field(..., description="Savol matni")
    answer: str = Field(..., description="Javob matni")
    category: str = Field("Umumiy", description="Kategoriya (Platforma, AI Baholash, Xavfsizlik, etc.)")
    order: int = Field(0, description="Tartib raqami")
    is_active: bool = Field(True, description="Faollik holati")


class FAQUpdateRequest(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    category: Optional[str] = None
    order: Optional[int] = None
    is_active: Optional[bool] = None


class FAQAdminResponse(BaseModel):
    id: int
    question: str
    answer: str
    category: str
    order: int
    is_active: bool
    translations: Optional[Dict[str, Dict[str, Any]]] = None


class PartnerCreateRequest(BaseModel):
    name: str = Field(..., description="Kompaniya nomi (masalan: IT Park)")
    category: str = Field("Hamkor", description="Toifasi (Venchur fond, Akselerator, IT Xab)")
    logo_url: Optional[str] = Field(None, description="Logo URL manzili")
    website_url: Optional[str] = Field(None, description="Veb-sayt manzili")
    description: Optional[str] = Field(None, description="Qisqacha tavsif")
    order: int = 0
    is_active: bool = True


class PartnerUpdateRequest(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    description: Optional[str] = None
    order: Optional[int] = None
    is_active: Optional[bool] = None


class PartnerResponse(BaseModel):
    id: int
    name: str
    category: str
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    description: Optional[str] = None
    order: int
    is_active: bool
    translations: Optional[Dict[str, Dict[str, Any]]] = None


class ProjectAdminCreateRequest(BaseModel):
    title: str = Field(..., description="Loyiha nomi")
    description: Optional[str] = Field("", description="Loyiha tavsifi")
    category: str = Field("EdTech", description="Kategoriya")
    stage: str = Field("MVP", description="Bosqich: IDEA, MVP, PROTOTYPE, GROWTH")
    status: str = Field("ACTIVE", description="Holat: ACTIVE, DRAFT, COMPLETED")
    problem_statement: Optional[str] = Field("", description="Muammo")
    solution_statement: Optional[str] = Field("", description="Yechim")
    founder_id: Optional[int] = Field(None, description="Asoschi ID raqami")
    is_public: bool = Field(True, description="Ommaviy yoki yopiq")


class ProjectAdminUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    stage: Optional[str] = None
    status: Optional[str] = None
    problem_statement: Optional[str] = None
    solution_statement: Optional[str] = None
    is_public: Optional[bool] = None


class ContractAdminCreateRequest(BaseModel):
    project_id: int
    founder_id: int
    specialist_id: int
    role_title: str = Field("Frontend dasturchi", description="Vakansiya / rol")
    responsibilities: Optional[str] = Field("React va mobil ilova ustida ishlash", description="Vazifalar")
    monthly_amount: Optional[float] = Field(3000000.0, description="Oylik to'lov miqdori")
    equity_percentage: Optional[float] = Field(10.0, description="Ulush foizi")
    status: str = Field("ACCEPTED", description="ACCEPTED, PENDING, REJECTED, CANCELLED")
    work_shape: Optional[str] = Field("Masofaviy", description="Masofaviy, Ofisda, Gibrid")
    duration_months: Optional[int] = Field(12, description="Davomiyligi oylarda")


class ContractAdminUpdateRequest(BaseModel):
    role_title: Optional[str] = None
    responsibilities: Optional[str] = None
    monthly_amount: Optional[float] = None
    equity_percentage: Optional[float] = None
    status: Optional[str] = None
    work_shape: Optional[str] = None
    duration_months: Optional[int] = None


class ModerationActionRequest(BaseModel):
    action: str = Field(..., description="resolve, dismiss, block_user")


class AdminStatsResponse(BaseModel):
    total_specialists: int
    total_projects: int
    total_faqs: int
    total_contracts: int
    total_partners: int = 0
    total_users: int
    average_match_score: float
    role_distribution: Dict[str, int]


# ==============================================================================
# STATS ENDPOINT
# ==============================================================================
_stats_cache = {"timestamp": 0.0, "data": None}

def invalidate_admin_cache():
    _stats_cache["timestamp"] = 0.0

def _set_cached_stats(data):
    _stats_cache["data"] = data
    _stats_cache["timestamp"] = time.time()
    return data

@router.get("/stats", response_model=AdminStatsResponse, summary="Admin Dashboard statistikasi")
def get_admin_stats(db: Session = Depends(get_db)):
    now = time.time()
    if _stats_cache["data"] is not None and (now - _stats_cache["timestamp"]) < 5.0:
        return _stats_cache["data"]
    total_specialists = db.query(SpecialistProfile).count()
    total_projects = db.query(Project).count()
    total_faqs = db.query(FAQItem).count()
    total_contracts = db.query(DigitalContract).count()
    total_partners = db.query(PartnerCompany).count()
    total_users = db.query(User).count()
    avg_score = db.query(func.avg(Invitation.match_score)).scalar() or 92.5

    # Role distribution
    roles = db.query(SpecialistProfile.title_role, func.count(SpecialistProfile.id)).group_by(SpecialistProfile.title_role).all()
    role_dist = {r[0]: r[1] for r in roles if r[0]}

    _resp = AdminStatsResponse(
        total_specialists=total_specialists,
        total_projects=total_projects,
        total_faqs=total_faqs,
        total_contracts=total_contracts,
        total_partners=total_partners,
        total_users=total_users,
        average_match_score=round(float(avg_score), 1),
        role_distribution=role_dist
    )
    return _set_cached_stats(_resp
    )


# ==============================================================================
# SPECIALISTS CRUD
# ==============================================================================
@router.get("/specialists", response_model=List[SpecialistAdminResponse], summary="Barcha mutaxassislarni ko'rish")
def list_specialists(
    search: Optional[str] = Query(None, description="Ism, kasb yoki ko'nikma bo'yicha qidirish"),
    role: Optional[str] = Query(None, description="Dasturchi yo'nalishi"),
    experience: Optional[str] = Query(None, description="Tajriba darajasi"),
    db: Session = Depends(get_db)
):
    query = db.query(SpecialistProfile).options(joinedload(SpecialistProfile.user)).join(User, SpecialistProfile.user_id == User.id)

    if search:
        search_filter = or_(
            User.full_name.ilike(f"%{search}%"),
            SpecialistProfile.title_role.ilike(f"%{search}%"),
            User.email.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)

    if role:
        query = query.filter(SpecialistProfile.title_role.ilike(f"%{role}%"))

    if experience:
        query = query.filter(SpecialistProfile.experience_level == experience)

    profiles = query.order_by(SpecialistProfile.id.desc()).all()

    result = []
    for p in profiles:
        u = p.user
        result.append(SpecialistAdminResponse(
            id=p.id,
            user_id=p.user_id,
            full_name=u.full_name if u else "Noma'lum",
            title_role=p.title_role,
            experience_level=p.experience_level,
            avatar_url=u.avatar_url if u else None,
            skills=p.skills or [],
            phone=u.phone if u else None,
            email=u.email if u else None,
            bio=p.bio or (u.bio if u else None),
            work_condition=p.work_condition or "Masofaviy",
            hourly_rate=p.hourly_rate,
            portfolio_url=p.portfolio_url,
            github_url=p.github_url,
            rating=p.rating or 5.0,
            availability_status=p.availability_status.value if hasattr(p.availability_status, 'value') else str(p.availability_status),
            created_at=u.created_at.strftime("%Y-%m-%d %H:%M") if u and u.created_at else None
        ))
    return result


@router.post("/specialists", response_model=SpecialistAdminResponse, status_code=status.HTTP_201_CREATED, summary="Yangi mutaxassis/nomzod qo'shish")
def create_specialist(req: SpecialistCreateRequest, db: Session = Depends(get_db)):
    # Telefon va Email takrorlanmasligini tekshirish
    if req.phone:
        clean_phone = req.phone.strip()
        existing_phone = db.query(User).filter(User.phone == clean_phone).first()
        if existing_phone:
            raise HTTPException(status_code=400, detail=f"'{clean_phone}' telefon raqami bilan mutaxassis allaqachon mavjud")

    generated_email = req.email.strip() if req.email else f"specialist_{uuid.uuid4().hex[:8]}@devstart.uz"
    existing_user = db.query(User).filter(User.email == generated_email).first()
    if existing_user:
        if req.email:
            raise HTTPException(status_code=400, detail=f"'{req.email}' emaili bilan mutaxassis allaqachon mavjud")
        generated_email = f"specialist_{uuid.uuid4().hex[:8]}@devstart.uz"

    # Status parsing
    status_enum = AvailabilityStatus.AVAILABLE
    if req.availability_status == "BUSY":
        status_enum = AvailabilityStatus.BUSY
    elif req.availability_status == "OPEN_TO_OFFERS":
        status_enum = AvailabilityStatus.OPEN_TO_OFFERS

    raw_password = (req.password or "1234").strip()
    user = User(
        full_name=req.full_name.strip(),
        email=generated_email,
        phone=req.phone.strip() if req.phone else None,
        hashed_password=get_password_hash(raw_password),
        avatar_url=req.avatar_url.strip() if req.avatar_url else None,
        bio=req.bio,
        role=UserRole.SPECIALIST,
        is_onboarded=True,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # 2. SpecialistProfile yaratish
    profile = SpecialistProfile(
        user_id=user.id,
        title_role=req.title_role.strip(),
        experience_level=req.experience_level.strip(),
        skills=req.skills or [],
        work_condition=req.work_condition.strip(),
        hourly_rate=req.hourly_rate,
        portfolio_url=req.portfolio_url.strip() if req.portfolio_url else None,
        github_url=req.github_url.strip() if req.github_url else None,
        bio=req.bio,
        availability_status=status_enum,
        rating=5.0
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    invalidate_admin_cache()
    return SpecialistAdminResponse(
        id=profile.id,
        user_id=user.id,
        full_name=user.full_name,
        title_role=profile.title_role,
        experience_level=profile.experience_level,
        avatar_url=user.avatar_url,
        skills=profile.skills or [],
        phone=user.phone,
        email=user.email,
        bio=profile.bio,
        work_condition=profile.work_condition,
        hourly_rate=profile.hourly_rate,
        portfolio_url=profile.portfolio_url,
        github_url=profile.github_url,
        rating=profile.rating,
        availability_status=profile.availability_status.value if hasattr(profile.availability_status, 'value') else str(profile.availability_status),
        created_at=user.created_at.strftime("%Y-%m-%d %H:%M") if user.created_at else None
    )


@router.get("/specialists/{id}", response_model=SpecialistAdminResponse, summary="Mutaxassis tafsiloti")
def get_specialist(id: int, db: Session = Depends(get_db)):
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.id == id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Mutaxassis topilmadi")
    u = profile.user
    invalidate_admin_cache()
    return SpecialistAdminResponse(
        id=profile.id,
        user_id=profile.user_id,
        full_name=u.full_name if u else "Noma'lum",
        title_role=profile.title_role,
        experience_level=profile.experience_level,
        avatar_url=u.avatar_url if u else None,
        skills=profile.skills or [],
        phone=u.phone if u else None,
        email=u.email if u else None,
        bio=profile.bio,
        work_condition=profile.work_condition,
        hourly_rate=profile.hourly_rate,
        portfolio_url=profile.portfolio_url,
        github_url=profile.github_url,
        rating=profile.rating,
        availability_status=profile.availability_status.value if hasattr(profile.availability_status, 'value') else str(profile.availability_status),
        created_at=u.created_at.strftime("%Y-%m-%d %H:%M") if u and u.created_at else None
    )


@router.put("/specialists/{id}", response_model=SpecialistAdminResponse, summary="Mutaxassisni tahrirlash")
def update_specialist(id: int, req: SpecialistUpdateRequest, db: Session = Depends(get_db)):
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.id == id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Mutaxassis topilmadi")
    
    u = profile.user
    if req.full_name is not None and u:
        u.full_name = req.full_name.strip()
    if req.avatar_url is not None and u:
        u.avatar_url = req.avatar_url.strip() if req.avatar_url else None
    if req.phone is not None and u:
        u.phone = req.phone.strip() if req.phone else None
    if req.email is not None and u:
        u.email = req.email.strip() if req.email else None
    if req.password is not None and u:
        clean_pwd = req.password.strip()
        if clean_pwd:
            u.hashed_password = get_password_hash(clean_pwd)
    
    if req.title_role is not None:
        profile.title_role = req.title_role.strip()
    if req.experience_level is not None:
        profile.experience_level = req.experience_level.strip()
    if req.skills is not None:
        profile.skills = req.skills
    if req.work_condition is not None:
        profile.work_condition = req.work_condition.strip()
    if req.hourly_rate is not None:
        profile.hourly_rate = req.hourly_rate
    if req.portfolio_url is not None:
        profile.portfolio_url = req.portfolio_url.strip() if req.portfolio_url else None
    if req.github_url is not None:
        profile.github_url = req.github_url.strip() if req.github_url else None
    if req.bio is not None:
        profile.bio = req.bio
        if u:
            u.bio = req.bio
    if req.availability_status is not None:
        if req.availability_status == "BUSY":
            profile.availability_status = AvailabilityStatus.BUSY
        elif req.availability_status == "OPEN_TO_OFFERS":
            profile.availability_status = AvailabilityStatus.OPEN_TO_OFFERS
        else:
            profile.availability_status = AvailabilityStatus.AVAILABLE

    db.commit()
    db.refresh(profile)
    if u:
        db.refresh(u)

    invalidate_admin_cache()
    return SpecialistAdminResponse(
        id=profile.id,
        user_id=profile.user_id,
        full_name=u.full_name if u else "Noma'lum",
        title_role=profile.title_role,
        experience_level=profile.experience_level,
        avatar_url=u.avatar_url if u else None,
        skills=profile.skills or [],
        phone=u.phone if u else None,
        email=u.email if u else None,
        bio=profile.bio,
        work_condition=profile.work_condition,
        hourly_rate=profile.hourly_rate,
        portfolio_url=profile.portfolio_url,
        github_url=profile.github_url,
        rating=profile.rating,
        availability_status=profile.availability_status.value if hasattr(profile.availability_status, 'value') else str(profile.availability_status),
        created_at=u.created_at.strftime("%Y-%m-%d %H:%M") if u and u.created_at else None
    )


@router.delete("/specialists/{id}", status_code=status.HTTP_200_OK, summary="Mutaxassisni o'chirish")
def delete_specialist(id: int, db: Session = Depends(get_db)):
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.id == id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Mutaxassis topilmadi")

    user_id = profile.user_id
    user = db.query(User).filter(User.id == user_id).first()

    db.delete(profile)
    if user:
        db.delete(user)
    db.commit()

    invalidate_admin_cache()
    return {"message": "Mutaxassis muvaffaqiyatli o'chirildi", "id": id}


# ==============================================================================
# FAQ CRUD
# ==============================================================================
@router.get("/faqs", response_model=List[FAQAdminResponse], summary="Barcha FAQ savollarini ko'rish")
def list_faqs(category: Optional[str] = Query(None), db: Session = Depends(get_db)):
    query = db.query(FAQItem)
    if category:
        query = query.filter(FAQItem.category == category)
    faqs = query.order_by(FAQItem.order.asc(), FAQItem.id.asc()).all()
    return [
        FAQAdminResponse(
            id=f.id,
            question=f.question,
            answer=f.answer,
            category=f.category,
            order=f.order,
            is_active=f.is_active,
            translations=get_all_translations_for_entity(db, "faq_item", f.id)
        ) for f in faqs
    ]


@router.post("/faqs", response_model=FAQAdminResponse, status_code=status.HTTP_201_CREATED, summary="Yangi FAQ savolini qo'shish")
def create_faq(req: FAQCreateRequest, bg: BackgroundTasks = BackgroundTasks(), db: Session = Depends(get_db)):
    faq = FAQItem(
        question=req.question.strip(),
        answer=req.answer.strip(),
        category=req.category.strip(),
        order=req.order,
        is_active=req.is_active
    )
    db.add(faq)
    db.commit()
    db.refresh(faq)
    if bg:
        bg.add_task(_bg_sync_faq_translations, faq.id, faq.question, faq.answer, faq.category)
    return FAQAdminResponse(
        id=faq.id,
        question=faq.question,
        answer=faq.answer,
        category=faq.category,
        order=faq.order,
        is_active=faq.is_active,
        translations=get_all_translations_for_entity(db, "faq_item", faq.id)
    )


@router.put("/faqs/{id}", response_model=FAQAdminResponse, summary="FAQ savolini tahrirlash")
def update_faq(id: int, req: FAQUpdateRequest, bg: BackgroundTasks = BackgroundTasks(), db: Session = Depends(get_db)):
    faq = db.query(FAQItem).filter(FAQItem.id == id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ savoli topilmadi")

    if req.question is not None:
        faq.question = req.question.strip()
    if req.answer is not None:
        faq.answer = req.answer.strip()
    if req.category is not None:
        faq.category = req.category.strip()
    if req.order is not None:
        faq.order = req.order
    if req.is_active is not None:
        faq.is_active = req.is_active

    db.commit()
    db.refresh(faq)
    if bg:
        bg.add_task(_bg_sync_faq_translations, faq.id, faq.question, faq.answer, faq.category)
    return FAQAdminResponse(
        id=faq.id,
        question=faq.question,
        answer=faq.answer,
        category=faq.category,
        order=faq.order,
        is_active=faq.is_active,
        translations=get_all_translations_for_entity(db, "faq_item", faq.id)
    )


@router.delete("/faqs/{id}", status_code=status.HTTP_200_OK, summary="FAQ savolini o'chirish")
def delete_faq(id: int, db: Session = Depends(get_db)):
    faq = db.query(FAQItem).filter(FAQItem.id == id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ savoli topilmadi")
    db.delete(faq)
    db.commit()
    invalidate_admin_cache()
    return {"message": "FAQ savoli muvaffaqiyatli o'chirildi", "id": id}


# ==============================================================================
# PROJECTS & CONTRACTS (Qo'shimchalar)
# ==============================================================================
@router.get("/projects", summary="Startap loyihalari ro'yxati")
def list_projects(db: Session = Depends(get_db)):
    projects = db.query(Project).options(
        joinedload(Project.founder),
        selectinload(Project.roles)
    ).order_by(Project.id.desc()).all()
    result = []
    for p in projects:
        result.append({
            "id": p.id,
            "title": p.title,
            "category": p.category,
            "stage": p.stage.value if hasattr(p.stage, 'value') else str(p.stage),
            "status": p.status.value if hasattr(p.status, 'value') else str(p.status),
            "founder_name": p.founder.full_name if p.founder else "Noma'lum",
            "team_size": len(p.roles) if p.roles else 1,
            "created_at": p.created_at.strftime("%Y-%m-%d") if p.created_at else None
        })
    return result


# ==============================================================================
# PARTNERS CRUD (HAMKOR KOMPANIYALAR)
# ==============================================================================
@router.get("/partners", response_model=List[PartnerResponse], summary="Barcha hamkor kompaniyalarni ko'rish")
def list_partners(db: Session = Depends(get_db)):
    partners = db.query(PartnerCompany).order_by(PartnerCompany.order.asc(), PartnerCompany.id.asc()).all()
    return [
        PartnerResponse(
            id=p.id,
            name=p.name,
            category=p.category,
            logo_url=p.logo_url,
            website_url=p.website_url,
            description=p.description,
            order=p.order,
            is_active=p.is_active,
            translations=get_all_translations_for_entity(db, "partner_company", p.id)
        ) for p in partners
    ]


@router.post("/partners", response_model=PartnerResponse, status_code=status.HTTP_201_CREATED, summary="Yangi hamkor kompaniya qo'shish")
def create_partner(req: PartnerCreateRequest, bg: BackgroundTasks = BackgroundTasks(), db: Session = Depends(get_db)):
    partner = PartnerCompany(
        name=req.name.strip(),
        category=req.category.strip(),
        logo_url=req.logo_url.strip() if req.logo_url else None,
        website_url=req.website_url.strip() if req.website_url else None,
        description=req.description.strip() if req.description else None,
        order=req.order,
        is_active=req.is_active
    )
    db.add(partner)
    db.commit()
    db.refresh(partner)
    if bg:
        bg.add_task(_bg_sync_partner_translations, partner.id, partner.name, partner.category, partner.description)
    return PartnerResponse(
        id=partner.id,
        name=partner.name,
        category=partner.category,
        logo_url=partner.logo_url,
        website_url=partner.website_url,
        description=partner.description,
        order=partner.order,
        is_active=partner.is_active,
        translations=get_all_translations_for_entity(db, "partner_company", partner.id)
    )


@router.put("/partners/{id}", response_model=PartnerResponse, summary="Hamkor kompaniyani tahrirlash")
def update_partner(id: int, req: PartnerUpdateRequest, bg: BackgroundTasks = BackgroundTasks(), db: Session = Depends(get_db)):
    partner = db.query(PartnerCompany).filter(PartnerCompany.id == id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Hamkor kompaniya topilmadi")

    if req.name is not None:
        partner.name = req.name.strip()
    if req.category is not None:
        partner.category = req.category.strip()
    if req.logo_url is not None:
        partner.logo_url = req.logo_url.strip() if req.logo_url else None
    if req.website_url is not None:
        partner.website_url = req.website_url.strip() if req.website_url else None
    if req.description is not None:
        partner.description = req.description.strip() if req.description else None
    if req.order is not None:
        partner.order = req.order
    if req.is_active is not None:
        partner.is_active = req.is_active

    db.commit()
    db.refresh(partner)
    if bg:
        bg.add_task(_bg_sync_partner_translations, partner.id, partner.name, partner.category, partner.description)
    return PartnerResponse(
        id=partner.id,
        name=partner.name,
        category=partner.category,
        logo_url=partner.logo_url,
        website_url=partner.website_url,
        description=partner.description,
        order=partner.order,
        is_active=partner.is_active,
        translations=get_all_translations_for_entity(db, "partner_company", partner.id)
    )


@router.delete("/partners/{id}", status_code=status.HTTP_200_OK, summary="Hamkor kompaniyani o'chirish")
def delete_partner(id: int, db: Session = Depends(get_db)):
    partner = db.query(PartnerCompany).filter(PartnerCompany.id == id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Hamkor kompaniya topilmadi")
    db.delete(partner)
    db.commit()
    invalidate_admin_cache()
    return {"message": "Hamkor kompaniya muvaffaqiyatli o'chirildi", "id": id}


# ==============================================================================
# AVATAR UPLOAD HELPER
# ==============================================================================
@router.post("/upload-avatar", summary="Profil rasmini yuklash")
def upload_avatar(file: UploadFile = File(...)):
    # Ruxsat etilgan turlar
    allowed_exts = [".png", ".jpg", ".jpeg", ".webp", ".svg"]
    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in allowed_exts:
        ext = ".png"

    os.makedirs("web/uploads", exist_ok=True)
    filename = f"avatar_{uuid.uuid4().hex[:12]}{ext.lower()}"
    filepath = os.path.join("web", "uploads", filename)

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "url": f"/web/uploads/{filename}",
        "filename": filename,
        "message": "Rasm muvaffaqiyatli yuklandi"
    }


# ==============================================================================
# SAYT SOZLAMALARI VA CMS (WEBSITE SETTINGS & CMS)
# ==============================================================================
@router.get("/settings", summary="Saytning barcha sozlamalarini olish")
def get_admin_site_settings(db: Session = Depends(get_db)):
    return get_all_settings(db)


@router.put("/settings", summary="Sayt sozlamalarini to'liq yangilash")
def update_admin_site_settings(payload: Dict[str, Any], db: Session = Depends(get_db)):
    updated = save_all_settings(db, payload)
    return {"message": "Sayt sozlamalari muvaffaqiyatli saqlandi", "settings": updated}


@router.post("/settings/reset", summary="Sayt sozlamalarini birlamchi holatga qaytarish")
def reset_admin_site_settings(db: Session = Depends(get_db)):
    defaults = reset_to_defaults(db)
    return {"message": "Sayt sozlamalari birlamchi holatga qaytarildi", "settings": defaults}


# ==============================================================================
# AUDIT LOGS & XAVFSIZLIK MONITORINGI (SECURITY & AUDIT)
# ==============================================================================
@router.get("/audit-logs", summary="Tizim xavfsizlik audit jurnali (Audit Logs)")
def get_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    action: Optional[str] = Query(None, description="Harakat turi bo'yicha filtr"),
    db: Session = Depends(get_db)
):
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action == action)
    logs = query.order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": log.id,
            "user_id": log.user_id,
            "user_email": log.user_email,
            "action": log.action,
            "entity_name": log.entity_name,
            "entity_id": log.entity_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "created_at": log.created_at.isoformat() if log.created_at else None
        }
        for log in logs
    ]


# ==============================================================================
# RAQAMLI SHARTNOMALAR MONITORINGI (CONTRACTS MODERATION)
# ==============================================================================
@router.get("/contracts", summary="Barcha raqamli shartnomalar ro'yxati (Admin)")
def get_admin_contracts(
    status: Optional[str] = Query(None, description="ACCEPTED, PENDING, REJECTED"),
    db: Session = Depends(get_db)
):
    query = db.query(DigitalContract).options(
        joinedload(DigitalContract.project),
        joinedload(DigitalContract.founder),
        joinedload(DigitalContract.specialist)
    )
    if status:
        query = query.filter(DigitalContract.status == status)
    contracts = query.order_by(DigitalContract.created_at.desc()).all()
    return [
        {
            "id": c.id,
            "contract_number": c.contract_number or f"#{324120 + c.id}",
            "project_title": c.project.title if c.project else "Noma'lum",
            "founder_name": c.founder.full_name if c.founder else "Noma'lum",
            "specialist_name": c.specialist.full_name if c.specialist else "Noma'lum",
            "role_title": c.role_title,
            "monthly_amount": c.monthly_amount,
            "equity_percentage": c.equity_percentage,
            "status": c.status.value if hasattr(c.status, 'value') else str(c.status),
            "created_at": c.created_at.isoformat() if c.created_at else None
        }
        for c in contracts
    ]


# ==============================================================================
# MODERATSIYA SHIKOYATLARI (UGC MODERATION REPORTS)
# ==============================================================================
@router.get("/moderation-reports", summary="Barcha shikoyatlar ro'yxati (Admin)")
def get_admin_moderation_reports(
    status: Optional[str] = Query(None, description="PENDING, REVIEWED, RESOLVED, DISMISSED"),
    db: Session = Depends(get_db)
):
    query = db.query(UserReport)
    if status:
        query = query.filter(UserReport.status == status)
    reports = query.order_by(UserReport.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "reporter_id": r.reporter_id,
            "reported_user_id": r.reported_user_id,
            "project_id": r.project_id,
            "reason": r.reason,
            "details": r.details,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in reports
    ]


@router.post("/moderation-reports/{report_id}/status", summary="Shikoyat holatini o'zgartirish (Admin)")
def update_report_status(
    report_id: int,
    status_val: str = Query(..., description="RESOLVED, DISMISSED, REVIEWED"),
    db: Session = Depends(get_db)
):
    report = db.query(UserReport).filter(UserReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Shikoyat topilmadi")
    report.status = status_val
    db.commit()
    return {"message": f"Shikoyat holati '{status_val}' ga o'zgartirildi", "id": report.id, "status": report.status}


# ==============================================================================
# CSV EKSPORT (EXPORT REPORTS TO CSV)
# ==============================================================================
@router.get("/export-csv/{entity}", summary="Hisobotlarni CSV formatida yuklab olish")
def export_entity_to_csv(entity: str, db: Session = Depends(get_db)):
    output = io.StringIO()
    writer = csv.writer(output)

    if entity == "users":
        writer.writerow(["ID", "Full Name", "Phone", "Email", "Role", "Is Active", "Created At"])
        users = db.query(User).all()
        for u in users:
            writer.writerow([u.id, u.full_name, u.phone or "", u.email or "", u.role.value if hasattr(u.role, 'value') else str(u.role), u.is_active, u.created_at])
        filename = "devstart_users.csv"
    elif entity == "specialists":
        writer.writerow(["ID", "Name", "Role", "Experience", "Skills", "Phone", "Email", "Status"])
        specs = db.query(SpecialistProfile).join(User).all()
        for s in specs:
            skills_str = ", ".join(s.skills) if s.skills else ""
            writer.writerow([s.id, s.user.full_name if s.user else "", s.title_role, s.experience_level, skills_str, s.user.phone if s.user else "", s.user.email if s.user else "", s.availability_status.value if hasattr(s.availability_status, 'value') else str(s.availability_status)])
        filename = "devstart_specialists.csv"
    elif entity == "contracts":
        writer.writerow(["ID", "Contract Number", "Project", "Founder", "Specialist", "Role", "Salary", "Equity %", "Status", "Date"])
        contracts = db.query(DigitalContract).all()
        for c in contracts:
            writer.writerow([c.id, c.contract_number or f"#{c.id}", c.project.title if c.project else "", c.founder.full_name if c.founder else "", c.specialist.full_name if c.specialist else "", c.role_title, c.monthly_amount, c.equity_percentage, c.status.value if hasattr(c.status, 'value') else str(c.status), c.created_at])
        filename = "devstart_contracts.csv"
    elif entity == "audit_logs":
        writer.writerow(["ID", "User ID", "User Email", "Action", "Entity", "IP Address", "Timestamp"])
        logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(500).all()
        for l in logs:
            writer.writerow([l.id, l.user_id, l.user_email or "", l.action, l.entity_name or "", l.ip_address or "", l.created_at])
        filename = "devstart_audit_logs.csv"
    elif entity == "projects":
        writer.writerow(["ID", "Title", "Category", "Stage", "Status", "Founder", "Created At"])
        projs = db.query(Project).all()
        for p in projs:
            writer.writerow([p.id, p.title, p.category, p.stage.value if hasattr(p.stage, 'value') else str(p.stage), p.status.value if hasattr(p.status, 'value') else str(p.status), p.founder.full_name if p.founder else "", p.created_at])
        filename = "devstart_projects.csv"
    else:
        raise HTTPException(status_code=400, detail="Mavjud entity'lar: users, specialists, contracts, audit_logs, projects")

    csv_data = output.getvalue()
    output.close()

    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )




# ==============================================================================
# ADMIN RBAC, AUTH & ADVANCED MANAGEMENT EXTENSIONS
# ==============================================================================

# --- RBAC Matrix Definition ---
ROLE_PERMISSIONS: Dict[str, List[str]] = {
    "SUPER_ADMIN": [
        "*", "all",
        "users:read", "users:write", "users:delete",
        "projects:read", "projects:write", "projects:delete",
        "specialists:read", "specialists:write", "specialists:delete",
        "contracts:read", "contracts:write", "contracts:delete",
        "partners:read", "partners:write", "partners:delete",
        "faqs:read", "faqs:write", "faqs:delete",
        "settings:read", "settings:write",
        "notifications:broadcast",
        "audit:read",
        "system:health", "system:backup", "system:restore"
    ],
    "ADMIN": [
        "users:read", "users:write",
        "projects:read", "projects:write", "projects:delete",
        "specialists:read", "specialists:write", "specialists:delete",
        "contracts:read", "contracts:write",
        "partners:read", "partners:write", "partners:delete",
        "faqs:read", "faqs:write", "faqs:delete",
        "settings:read", "settings:write",
        "notifications:broadcast",
        "audit:read",
        "system:health"
    ],
    "DEVELOPER": [
        "*", "all",
        "users:read", "users:write",
        "projects:read", "projects:write",
        "specialists:read", "specialists:write",
        "contracts:read",
        "partners:read",
        "faqs:read", "faqs:write",
        "settings:read", "settings:write",
        "system:health", "system:backup", "system:restore",
        "audit:read"
    ],
    "MANAGER": [
        "users:read", "users:write",
        "projects:read", "projects:write",
        "specialists:read",
        "contracts:read", "contracts:write",
        "partners:read",
        "faqs:read",
        "notifications:broadcast",
        "audit:read"
    ],
    "MODERATOR": [
        "users:read",
        "projects:read", "projects:write",
        "specialists:read",
        "contracts:read",
        "faqs:read",
        "moderation:manage",
        "audit:read"
    ],
    "OPERATOR": [
        "users:read",
        "projects:read",
        "specialists:read",
        "contracts:read",
        "faqs:read"
    ]
}

# --- In-memory Rate Limiter for Login (5 attempts in 15 mins) ---
_failed_logins: Dict[str, List[float]] = {}

def check_login_rate_limit(key: str):
    now = time.time()
    cutoff = now - 900  # 15 mins
    attempts = [t for t in _failed_logins.get(key, []) if t > cutoff]
    _failed_logins[key] = attempts
    if len(attempts) >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Juda ko'p muvaffaqiyatsiz kirish urinishlari. Xavfsizlik yuzasidan tizim 15 daqiqaga bloklandi."
        )

def record_failed_login(key: str):
    now = time.time()
    _failed_logins.setdefault(key, []).append(now)

def clear_failed_login(key: str):
    if key in _failed_logins:
        del _failed_logins[key]


def ensure_super_admin(db: Session) -> User:
    """Yagona Super Admin (+998934472477) mavjudligini ta'minlash va boshqa barcha super adminlarni tozalash."""
    admin = db.query(User).filter(User.phone == "+998934472477").first()
    if not admin:
        admin = User(
            phone="+998934472477",
            email="kozimovmuhammadsodiq4472477@gmail.com",
            hashed_password=get_password_hash("20Muhammadsodiq11"),
            first_name="Muhammadsodiq",
            last_name="Admin",
            full_name="Muhammadsodiq (Super Admin)",
            role=UserRole.SUPER_ADMIN,
            is_superuser=True,
            is_active=True,
            is_onboarded=True
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
    else:
        admin.role = UserRole.SUPER_ADMIN
        admin.is_superuser = True
        admin.is_active = True
        admin.full_name = "Muhammadsodiq (Super Admin)"
        admin.hashed_password = get_password_hash("20Muhammadsodiq11")
        db.commit()

    # Boshqa barcha super adminlarni butunlay o'chirish
    other_super_admins = db.query(User).filter(
        (User.role == UserRole.SUPER_ADMIN) | (User.is_superuser == True),
        User.phone != "+998934472477"
    ).all()
    for o in other_super_admins:
        db.delete(o)
    if other_super_admins:
        db.commit()

    # Menejer (+998907777777 / ManagerPass123!)
    manager = db.query(User).filter(or_(User.email == "manager@devstart.uz", User.phone == "+998907777777")).first()
    if not manager:
        manager = User(
            phone="+998907777777",
            email="manager@devstart.uz",
            hashed_password=get_password_hash("ManagerPass123!"),
            first_name="DevStart",
            last_name="Menejer",
            full_name="DevStartBridge Menejeri",
            role=UserRole.MANAGER,
            is_superuser=False,
            is_active=True,
            is_onboarded=True
        )
        db.add(manager)
        db.commit()
    else:
        if not manager.hashed_password or not verify_password("ManagerPass123!", manager.hashed_password):
            manager.hashed_password = get_password_hash("ManagerPass123!")
            db.commit()

    # Dasturchi (+998908888888 / DevPass123!)
    developer = db.query(User).filter(or_(User.email == "dev@devstart.uz", User.phone == "+998908888888")).first()
    if not developer:
        developer = User(
            phone="+998908888888",
            email="dev@devstart.uz",
            hashed_password=get_password_hash("DevPass123!"),
            first_name="DevStart",
            last_name="Dasturchi",
            full_name="DevStartBridge Dasturchisi",
            role=UserRole.DEVELOPER,
            is_superuser=False,
            is_active=True,
            is_onboarded=True
        )
        db.add(developer)
        db.commit()
    else:
        if not developer.hashed_password or not verify_password("DevPass123!", developer.hashed_password):
            developer.hashed_password = get_password_hash("DevPass123!")
            db.commit()

    return admin


# --- Schemas ---
class AdminCheckEmailRequest(BaseModel):
    email: Optional[str] = None
    login: Optional[str] = None
    phone: Optional[str] = None

class AdminLoginRequest(BaseModel):
    email: Optional[str] = None
    login: Optional[str] = None
    phone: Optional[str] = None
    password: str = Field(..., example="AdminPass123!")

class AdminChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

class UserAdminCreateRequest(BaseModel):
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    password: Optional[str] = None
    role: str = "FOUNDER"
    is_active: bool = True
    is_superuser: bool = False

class UserAdminUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None

class BulkActionRequest(BaseModel):
    action: str = Field(..., description="delete, activate, block, change_role")
    ids: List[int]
    role: Optional[str] = None

class BroadcastNotificationRequest(BaseModel):
    title: str
    message: str
    target_role: Optional[str] = "ALL"  # ALL, FOUNDER, SPECIALIST, ADMIN, MENTOR, INACTIVE
    subtitle: Optional[str] = None
    action_url: Optional[str] = None
    user_id: Optional[int] = None # Aniq bitta foydalanuvchiga yuborish uchun


class AINotificationGenerateRequest(BaseModel):
    target_audience: Optional[str] = "ALL"  # ALL, FOUNDER, SPECIALIST, MENTOR, INACTIVE
    prompt: Optional[str] = None
    project_id: Optional[int] = None


# --- 1. Admin Authentication Endpoints ---

@router.post("/auth/check-email", summary="Gmail manzil bazada va ruxsat etilganlar ro'yxatida mavjudligini tekshirish")
def check_admin_or_mentor_email(req: AdminCheckEmailRequest, request: Request, db: Session = Depends(get_db)):
    """
    Gmail manzil bazadagi mutaxassis yoki tasdiqlangan ma'murlar orasida mavjudligini tekshirish.
    Agar kiritilgan Gmail bazadagiga to'g'ri kelmasa:
    Parol mutlaqo so'ralmaydi va darhol 404 ga yo'naltiriladi!
    """
    host = request.headers.get("host", "").lower()
    redirect_404 = "https://devstartbridge.uz/404" if "devstartbridge.uz" in host else "/404"

    identifier = (req.email or req.login or req.phone or "").strip()
    if not identifier:
        return JSONResponse(
            status_code=200,
            content={
                "allowed": False,
                "detail": "Gmail manzil yoki login kiritilmadi.",
                "redirect_url": redirect_404
            }
        )

    clean_digits = re.sub(r'\D', '', identifier)
    possible_phones = [identifier]
    if clean_digits:
        possible_phones.extend([f"+{clean_digits}", clean_digits])
        if clean_digits.startswith("998") and len(clean_digits) == 12:
            possible_phones.append(f"+{clean_digits}")
            possible_phones.append(clean_digits[3:])
        elif len(clean_digits) == 9:
            possible_phones.append(f"+998{clean_digits}")
            possible_phones.append(f"998{clean_digits}")

    user = db.query(User).filter(
        or_(
            func.lower(User.email) == identifier.lower(),
            User.email.ilike(identifier),
            User.phone.in_(possible_phones),
            User.phone == identifier
        )
    ).first()

    if not user or not user.is_active:
        return JSONResponse(
            status_code=200,
            content={
                "allowed": False,
                "detail": "Bazada bunday Gmail manzil yoki foydalanuvchi topilmadi.",
                "redirect_url": redirect_404
            }
        )

    role_val = user.role.value if hasattr(user.role, 'value') else str(user.role)
    allowed_admin_roles = ["SUPER_ADMIN", "ADMIN", "DEVELOPER", "MANAGER", "MODERATOR", "OPERATOR", "SPECIALIST"]
    if role_val not in allowed_admin_roles and not user.is_superuser:
        return JSONResponse(
            status_code=200,
            content={
                "allowed": False,
                "detail": "Ushbu hisobga kirish huquqi yo'q.",
                "redirect_url": redirect_404
            }
        )

    user_email = (user.email or "").strip().lower()
    allowed_emails = [e.lower() for e in settings.ALLOWED_ADMIN_EMAILS if e]

    is_specialist = False
    if user.id:
        spec_profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == user.id).first()
        if spec_profile or role_val in ["SPECIALIST", "MANAGER"]:
            is_specialist = True

    is_whitelisted = (
        user.is_superuser
        or user.phone == "+998934472477"
        or (user_email and user_email in allowed_emails)
        or is_specialist
    )

    if not is_whitelisted:
        return JSONResponse(
            status_code=200,
            content={
                "allowed": False,
                "detail": "Ruxsat etilmagan hisob!",
                "redirect_url": redirect_404
            }
        )

    return {
        "allowed": True,
        "full_name": user.full_name,
        "email": user.email,
        "role": role_val,
        "message": "Gmail manzil tasdiqlandi. Iltimos, parolingizni kiriting."
    }


@router.post("/auth/login", summary="Admin tizimiga kirish (JWT + RBAC)")
def admin_login(req: AdminLoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    identifier = (req.login or req.phone or req.email or "").strip()
    if not identifier:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Telefon raqami yoki login kiritilishi shart."
        )

    ip = request.client.host if request.client else "127.0.0.1"
    rate_key = f"{ip}:{identifier.lower()}"
    check_login_rate_limit(rate_key)

    ensure_super_admin(db)

    clean_digits = re.sub(r'\D', '', identifier)
    possible_phones = [identifier]
    if clean_digits:
        possible_phones.extend([f"+{clean_digits}", clean_digits])
        if clean_digits.startswith("998") and len(clean_digits) == 12:
            possible_phones.append(f"+{clean_digits}")
            possible_phones.append(clean_digits[3:])
        elif len(clean_digits) == 9:
            possible_phones.append(f"+998{clean_digits}")
            possible_phones.append(f"998{clean_digits}")

    user = db.query(User).filter(
        or_(
            User.email.ilike(identifier),
            User.phone.in_(possible_phones),
            User.phone == identifier
        )
    ).first()

    if not user or not user.hashed_password:
        record_failed_login(rate_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telefon raqam yoki parol noto'g'ri kiritildi."
        )

    if not verify_password(req.password, user.hashed_password):
        record_failed_login(rate_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telefon raqam yoki parol noto'g'ri kiritildi."
        )

    # Rolni tekshirish
    # Rolni tekshirish (Adminlar, Menejerlar va Mutaxassislar bo'limi a'zolari)
    role_val = user.role.value if hasattr(user.role, 'value') else str(user.role)
    allowed_admin_roles = ["SUPER_ADMIN", "ADMIN", "DEVELOPER", "MANAGER", "MODERATOR", "OPERATOR", "SPECIALIST"]
    if role_val not in allowed_admin_roles and not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ushbu hisob boshqaruv yoki mentor portaliga kirish huquqiga ega emas."
        )

    # Email / Gmail Whitelist tekshiruvi:
    # 1. Super Admin (+998934472477 yoki is_superuser)
    # 2. settings.ALLOWED_ADMIN_EMAILS ro'yxatidagi ma'murlar
    # 3. Mutaxassislar bo'limida ro'yxatdan o'tgan mutaxassislar (SpecialistProfile yoki SPECIALIST roli)
    user_email = (user.email or "").strip().lower()
    allowed_emails = [e.lower() for e in settings.ALLOWED_ADMIN_EMAILS if e]

    is_specialist = False
    if user.id:
        spec_profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == user.id).first()
        if spec_profile or role_val in ["SPECIALIST", "MANAGER"]:
            is_specialist = True

    is_whitelisted = (
        user.is_superuser
        or user.phone == "+998934472477"
        or (user_email and user_email in allowed_emails)
        or is_specialist
    )
    if not is_whitelisted:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ruxsat etilmagan hisob! Faqat mutaxassislar bo'limidagi mutaxassislar va tasdiqlangan ma'murlar kira oladi. Asosiy saytga yo'naltirilmoqdasiz."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hisob ma'murlar tomonidan bloklangan."
        )

    clear_failed_login(rate_key)

    # JWT Access Token (7 kunlik)
    token = create_access_token(
        subject=str(user.id),
        role=role_val,
        expires_delta=timedelta(days=7)
    )

    # Audit log yozish
    try:
        audit = AuditLog(
            user_id=user.id,
            user_email=user.email,
            action="ADMIN_LOGIN",
            entity_name="AdminAuth",
            entity_id=str(user.id),
            details=f"Admin panelga kirish: {user.full_name} ({role_val})",
            ip_address=ip
        )
        db.add(audit)
        db.commit()
    except Exception:
        pass

    permissions = ROLE_PERMISSIONS.get(role_val, ROLE_PERMISSIONS.get("OPERATOR", []))

    try:
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            max_age=86400 * 7,
            samesite="lax"
        )
        response.set_cookie(
            key="devstart_admin_token",
            value=token,
            httponly=True,
            max_age=86400 * 7,
            samesite="lax"
        )
    except Exception:
        pass

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "phone": user.phone,
            "role": role_val,
            "is_superuser": bool(user.is_superuser),
            "permissions": permissions
        }
    }


@router.get("/auth/me", summary="Joriy admin profili va ruxsatlarini olish")
def get_admin_me(
    authorization: Optional[str] = Header(None),
    token_param: Optional[str] = Query(None, alias="token"),
    db: Session = Depends(get_db)
):
    token = None
    if authorization and authorization.startswith("Bearer "):
        token = authorization.replace("Bearer ", "").strip()
    elif token_param:
        token = token_param.strip()

    ensure_super_admin(db)

    if not token:
        raise HTTPException(status_code=401, detail="Token talab etiladi. Iltimos, telefon raqam va parol bilan tizimga kiring.")

    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Yaroqsiz yoki muddati o'tgan token")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=404, detail="Admin topilmadi")

    role_val = user.role.value if hasattr(user.role, 'value') else str(user.role)

    # Email Whitelist tekshiruvi
    user_email = (user.email or "").strip().lower()
    allowed_emails = [e.lower() for e in settings.ALLOWED_ADMIN_EMAILS]
    is_whitelisted = (user_email in allowed_emails) or (user.phone == "+998934472477")
    if not is_whitelisted:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ruxsat etilmagan hisob. Sizning emailingiz ruxsat etilganlar ro'yxatida yo'q. Asosiy saytga yo'naltirilmoqdasiz."
        )

    permissions = ROLE_PERMISSIONS.get(role_val, ROLE_PERMISSIONS.get("OPERATOR", []))

    try:
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            max_age=86400 * 7,
            samesite="lax"
        )
        response.set_cookie(
            key="devstart_admin_token",
            value=token,
            httponly=True,
            max_age=86400 * 7,
            samesite="lax"
        )
    except Exception:
        pass

    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "role": role_val,
        "is_superuser": bool(user.is_superuser),
        "permissions": permissions
    }


@router.post("/auth/change-password", summary="Admin o'z parolini o'zgartirishi")
def admin_change_password(
    req: AdminChangePasswordRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    token = authorization.replace("Bearer ", "").strip() if authorization and authorization.startswith("Bearer ") else None
    if not token:
        raise HTTPException(status_code=401, detail="Avval tizimga kiring")
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Token muddati tugagan")

    user = db.query(User).filter(User.id == int(payload.get("sub"))).first()
    if not user or not verify_password(req.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Eski parol noto'g'ri")

    user.hashed_password = get_password_hash(req.new_password)
    db.commit()
    return {"message": "Parol muvaffaqiyatli o'zgartirildi"}


@router.get("/roles-permissions", summary="Barcha rollar va ruxsatlar matritsasi")
def get_roles_permissions():
    return {
        "roles": [
            {
                "id": "SUPER_ADMIN",
                "name": "Super Administrator",
                "description": "Barcha modullarga cheksiz boshqaruv huquqi (baza, sozlamalar, rollar)",
                "permissions": ROLE_PERMISSIONS["SUPER_ADMIN"]
            },
            {
                "id": "ADMIN",
                "name": "Administrator",
                "description": "Foydalanuvchilar, loyihalar va shartnomalarni to'liq boshqarish",
                "permissions": ROLE_PERMISSIONS["ADMIN"]
            },
            {
                "id": "DEVELOPER",
                "name": "DevStartBridge Dasturchisi",
                "description": "Texnik boshqaruv, tizim sog'ligi, zaxira nusxalari va monitoring",
                "permissions": ROLE_PERMISSIONS["DEVELOPER"]
            },
            {
                "id": "MANAGER",
                "name": "DevStartBridge Menejeri",
                "description": "Startaplar, loyihalar, arizalar va shartnomalarni boshqarish",
                "permissions": ROLE_PERMISSIONS["MANAGER"]
            },
            {
                "id": "MODERATOR",
                "name": "Moderator",
                "description": "Kontentni tekshirish, loyihalarni tasdiqlash va shikoyatlarni ko'rish",
                "permissions": ROLE_PERMISSIONS["MODERATOR"]
            },
            {
                "id": "OPERATOR",
                "name": "Qo'llab-quvvatlash Operatori",
                "description": "Faqat ko'rish va ma'lumot qidirish (Read-only / Support)",
                "permissions": ROLE_PERMISSIONS["OPERATOR"]
            }
        ],
        "all_permissions": [
            "users:read", "users:write", "users:delete",
            "projects:read", "projects:write", "projects:delete",
            "specialists:read", "specialists:write", "specialists:delete",
            "contracts:read", "contracts:write", "contracts:delete",
            "partners:read", "partners:write", "partners:delete",
            "faqs:read", "faqs:write", "faqs:delete",
            "settings:read", "settings:write",
            "notifications:broadcast",
            "audit:read",
            "system:health", "system:backup", "system:restore"
        ]
    }


# --- 2. Users Management (To'liq CRUD, Qidiruv, Filtr, Pagination, Bulk) ---

@router.get("/users", summary="Barcha foydalanuvchilar ro'yxati (Qidiruv & Pagination)")
def get_admin_users(
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(15, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(User)

    if search:
        s = f"%{search.strip()}%"
        query = query.filter(
            or_(
                User.full_name.ilike(s),
                User.email.ilike(s),
                User.phone.ilike(s)
            )
        )

    if role:
        query = query.filter(User.role == role)

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    total = query.count()
    users = query.order_by(User.id.desc()).offset((page - 1) * limit).limit(limit).all()

    items = []
    for u in users:
        role_str = u.role.value if hasattr(u.role, 'value') else str(u.role)
        items.append({
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "phone": u.phone,
            "role": role_str,
            "is_active": u.is_active,
            "is_superuser": bool(u.is_superuser),
            "is_onboarded": bool(u.is_onboarded),
            "created_at": u.created_at.strftime("%Y-%m-%d %H:%M") if u.created_at else None,
            "projects_count": len(u.projects) if u.projects else 0,
            "has_specialist_profile": u.specialist_profile is not None
        })

    pages = max(1, (total + limit - 1) // limit)
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": pages
    }


@router.post("/users", summary="Yangi foydalanuvchi yoki admin qo'shish")
def create_admin_user(req: UserAdminCreateRequest, db: Session = Depends(get_db)):
    role_clean = (req.role or "FOUNDER").strip().upper()
    is_team_role = role_clean in ["SUPER_ADMIN", "ADMIN", "DEVELOPER", "MANAGER", "MODERATOR", "OPERATOR"]

    if is_team_role:
        if not req.phone or not req.phone.strip():
            raise HTTPException(
                status_code=400,
                detail="DevStartBridge jamoasi a'zolari uchun telefon raqami (kirish logini) kiritilishi shart!"
            )
        if not req.password or len(req.password.strip()) < 6:
            raise HTTPException(
                status_code=400,
                detail="DevStartBridge jamoasi a'zolari uchun parol (kamida 6 ta belgi) kiritilishi shart!"
            )

    if req.email:
        exist = db.query(User).filter(User.email == req.email.strip()).first()
        if exist:
            raise HTTPException(status_code=400, detail="Ushbu email bilan hisob mavjud")
    if req.phone:
        exist = db.query(User).filter(User.phone == req.phone.strip()).first()
        if exist:
            raise HTTPException(status_code=400, detail="Ushbu telefon bilan hisob mavjud")

    try:
        user_role = UserRole(role_clean)
    except ValueError:
        user_role = UserRole.FOUNDER

    password_to_hash = req.password.strip() if req.password and req.password.strip() else "DevStart2026!"

    user = User(
        full_name=req.full_name.strip(),
        email=req.email.strip().lower() if req.email else None,
        phone=req.phone.strip() if req.phone else None,
        hashed_password=get_password_hash(password_to_hash),
        role=user_role,
        is_active=req.is_active,
        is_superuser=req.is_superuser or (user_role == UserRole.SUPER_ADMIN),
        is_onboarded=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    invalidate_admin_cache()
    return {"message": "Foydalanuvchi muvaffaqiyatli yaratildi", "id": user.id}


@router.put("/users/{user_id}", summary="Foydalanuvchi ma'lumotlarini tahrirlash")
def update_admin_user(user_id: int, req: UserAdminUpdateRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    if req.full_name is not None:
        user.full_name = req.full_name.strip()
    if req.email is not None:
        user.email = req.email.strip().lower() if req.email else None
    if req.phone is not None:
        user.phone = req.phone.strip() if req.phone else None
    if req.password is not None and req.password.strip():
        user.hashed_password = get_password_hash(req.password.strip())
    if req.role is not None:
        try:
            user.role = UserRole(req.role)
            if user.role == UserRole.SUPER_ADMIN:
                user.is_superuser = True
        except ValueError:
            pass
    if req.is_active is not None:
        user.is_active = req.is_active
    if req.is_superuser is not None:
        user.is_superuser = req.is_superuser

    db.commit()
    invalidate_admin_cache()
    return {"message": "Foydalanuvchi yangilandi", "id": user.id}


@router.patch("/users/{user_id}/status", summary="Foydalanuvchini bloklash / faollashtirish")
def toggle_user_status(user_id: int, is_active: bool = Query(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    if user.email == "admin@devstart.uz" and not is_active:
        raise HTTPException(status_code=400, detail="Bosh Super Adminni bloklash mumkin emas")

    user.is_active = is_active
    db.commit()
    return {"message": "Holat o'zgartirildi", "id": user.id, "is_active": user.is_active}


@router.post("/users/{user_id}/reset-password", summary="Foydalanuvchi parolini qayta o'rnatish")
def reset_user_password(user_id: int, new_password: str = Query(..., min_length=6), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    user.hashed_password = get_password_hash(new_password)
    db.commit()
    return {"message": f"{user.full_name} uchun yangi parol o'rnatildi"}


def _delete_project_safely(db: Session, p: Project):
    """Loyihani unga bog'liq barcha shartnoma va rollari bilan birga xatosiz o'chirish."""
    db.query(DigitalContract).filter(DigitalContract.project_id == p.id).delete(synchronize_session=False)
    db.query(Invitation).filter(Invitation.project_id == p.id).delete(synchronize_session=False)
    db.query(ProjectResource).filter(ProjectResource.project_id == p.id).delete(synchronize_session=False)
    db.query(ProjectRole).filter(ProjectRole.project_id == p.id).delete(synchronize_session=False)
    db.query(ProjectEvaluation).filter(ProjectEvaluation.project_id == p.id).delete(synchronize_session=False)
    db.query(Bookmark).filter(Bookmark.item_id == p.id, Bookmark.item_type == "PROJECT").delete(synchronize_session=False)
    db.delete(p)


def _delete_user_safely(db: Session, user: User):
    """Foydalanuvchi va unga bog'liq barcha ma'lumotlarni xatosiz va to'liq o'chirish."""
    # 1. Takliflar (Invitations)
    db.query(Invitation).filter(
        (Invitation.sender_id == user.id) | (Invitation.recipient_id == user.id)
    ).delete(synchronize_session=False)

    # 2. Raqamli shartnomalar
    db.query(DigitalContract).filter(
        (DigitalContract.founder_id == user.id) | (DigitalContract.specialist_id == user.id)
    ).delete(synchronize_session=False)

    # 3. Shikoyatlar va bloklashlar
    db.query(UserReport).filter(
        (UserReport.reporter_id == user.id) | (UserReport.reported_user_id == user.id)
    ).delete(synchronize_session=False)
    db.query(BlockedUser).filter(
        (BlockedUser.blocker_id == user.id) | (BlockedUser.blocked_id == user.id)
    ).delete(synchronize_session=False)

    # 4. Bildirishnomalar va Bookmarklar
    db.query(Notification).filter(Notification.user_id == user.id).delete(synchronize_session=False)
    db.query(Bookmark).filter(Bookmark.user_id == user.id).delete(synchronize_session=False)

    # 5. AI Assistant sessiyalari
    ai_sessions = db.query(AIAssistantSession).filter(AIAssistantSession.user_id == user.id).all()
    for s in ai_sessions:
        db.query(AIAssistantMessage).filter(AIAssistantMessage.session_id == s.id).delete(synchronize_session=False)
        db.delete(s)

    # 6. Chat kanallari va xabarlari
    channels = db.query(ChatChannel).filter(
        (ChatChannel.user1_id == user.id) | (ChatChannel.user2_id == user.id)
    ).all()
    for ch in channels:
        db.query(ChatMessage).filter(ChatMessage.channel_id == ch.id).delete(synchronize_session=False)
        db.delete(ch)
    db.query(ChatMessage).filter(ChatMessage.sender_id == user.id).update(
        {ChatMessage.sender_id: None}, synchronize_session=False
    )

    # 7. Loyiha rollarida biriktirilgan mutaxassisni bo'shatish
    db.query(ProjectRole).filter(ProjectRole.assigned_specialist_id == user.id).update(
        {ProjectRole.assigned_specialist_id: None, ProjectRole.status: RoleStatus.VACANT},
        synchronize_session=False
    )

    # 8. Loyiha resurslari
    db.query(ProjectResource).filter(ProjectResource.uploader_id == user.id).update(
        {ProjectResource.uploader_id: None}, synchronize_session=False
    )

    # 9. Foydalanuvchi asos solgan loyihalar
    user_projects = db.query(Project).filter(Project.founder_id == user.id).all()
    for p in user_projects:
        _delete_project_safely(db, p)

    # 10. Mutaxassis profili
    db.query(SpecialistProfile).filter(SpecialistProfile.user_id == user.id).delete(synchronize_session=False)
    db.query(MentorProfile).filter(MentorProfile.user_id == user.id).delete(synchronize_session=False)
    db.query(MentorshipSession).filter((MentorshipSession.mentor_id == user.id) | (MentorshipSession.founder_id == user.id)).delete(synchronize_session=False)
    db.query(MentorActionItem).filter(MentorActionItem.mentor_id == user.id).delete(synchronize_session=False)
    db.query(StartupEvaluation).filter(StartupEvaluation.mentor_id == user.id).delete(synchronize_session=False)

    # 11. Audit loglaridagi bog'lanishni ajratish
    db.query(AuditLog).filter(AuditLog.user_id == user.id).update(
        {AuditLog.user_id: None}, synchronize_session=False
    )

    # 12. Foydalanuvchini o'chirish
    db.delete(user)


@router.delete("/users/{user_id}", summary="Foydalanuvchini o'chirish")
def delete_admin_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    if user.email == "admin@devstart.uz":
        raise HTTPException(status_code=400, detail="Bosh Super Adminni o'chirish mumkin emas")

    _delete_user_safely(db, user)
    db.commit()
    invalidate_admin_cache()
    return {"message": f"Foydalanuvchi #{user_id} muvaffaqiyatli o'chirildi"}


@router.post("/users/bulk-action", summary="Foydalanuvchilar bo'yicha ommaviy amallar")
def bulk_users_action(req: BulkActionRequest, db: Session = Depends(get_db)):
    if not req.ids:
        raise HTTPException(status_code=400, detail="Hech qanday foydalanuvchi tanlanmagan")

    users = db.query(User).filter(User.id.in_(req.ids)).all()
    affected = 0

    if req.action == "delete":
        for u in users:
            if u.email != "admin@devstart.uz":
                _delete_user_safely(db, u)
                affected += 1
    elif req.action == "activate":
        for u in users:
            u.is_active = True
            affected += 1
    elif req.action == "block":
        for u in users:
            if u.email != "admin@devstart.uz":
                u.is_active = False
                affected += 1
    elif req.action == "change_role" and req.role:
        try:
            target_role = UserRole(req.role)
            for u in users:
                u.role = target_role
                affected += 1
        except ValueError:
            raise HTTPException(status_code=400, detail="Noto'g'ri rol")

    db.commit()
    invalidate_admin_cache()
    return {"message": f"{affected} ta foydalanuvchiga '{req.action}' amali qo'llanildi"}


# --- 3. Projects Advanced Management ---

@router.patch("/projects/{project_id}/status", summary="Loyiha statusini o'zgartirish")
def update_project_status(project_id: int, status_val: str = Query(...), db: Session = Depends(get_db)):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")
    try:
        p.status = ProjectStatus(status_val)
    except ValueError:
        p.status = ProjectStatus.ACTIVE
    db.commit()
    return {"message": "Loyiha statusi o'zgartirildi", "id": p.id, "status": p.status.value}


@router.patch("/projects/{project_id}/stage", summary="Loyiha bosqichini o'zgartirish")
def update_project_stage(project_id: int, stage_val: str = Query(...), db: Session = Depends(get_db)):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")
    try:
        p.stage = ProjectStage(stage_val)
    except ValueError:
        p.stage = ProjectStage.IDEA
    db.commit()
    return {"message": "Loyiha bosqichi o'zgartirildi", "id": p.id, "stage": p.stage.value}


@router.delete("/projects/{project_id}", summary="Loyihani o'chirish")
def delete_admin_project(project_id: int, db: Session = Depends(get_db)):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")
    _delete_project_safely(db, p)
    db.commit()
    invalidate_admin_cache()
    return {"message": f"'{p.title}' loyihasi muvaffaqiyatli o'chirildi"}


@router.post("/projects/bulk-action", summary="Loyihalar bo'yicha ommaviy amallar")
def bulk_projects_action(req: BulkActionRequest, db: Session = Depends(get_db)):
    if not req.ids:
        raise HTTPException(status_code=400, detail="Loyihalar tanlanmagan")

    projs = db.query(Project).filter(Project.id.in_(req.ids)).all()
    affected = 0
    if req.action == "delete":
        for p in projs:
            _delete_project_safely(db, p)
            affected += 1
    elif req.action == "activate":
        for p in projs:
            p.status = ProjectStatus.ACTIVE
            affected += 1
    elif req.action == "archive":
        for p in projs:
            p.status = ProjectStatus.COMPLETED
            affected += 1

    db.commit()
    invalidate_admin_cache()
    return {"message": f"{affected} ta loyihaga '{req.action}' amali qo'llanildi"}


# --- 4. Broadcast Notifications & AI Notification Generator ---

@router.post("/broadcast-notification", summary="Barcha yoki ma'lum rol foydalanuvchilariga xabar va Firebase Push yuborish")
def broadcast_notification(req: BroadcastNotificationRequest, db: Session = Depends(get_db)):
    from app.services.ai_notification_service import AINotificationService

    specific_ids = [req.user_id] if req.user_id else None
    result = AINotificationService.send_broadcast(
        db=db,
        title=req.title,
        message=req.message,
        subtitle=req.subtitle or "Admin e'loni",
        action_url=req.action_url or "/",
        target_role=req.target_role or "ALL",
        specific_user_ids=specific_ids
    )
    return result


@router.post("/notifications/ai-generate", summary="AI yordamida tahliliy xabarnoma generatsiya qilish")
def generate_ai_notification(req: AINotificationGenerateRequest, db: Session = Depends(get_db)):
    from app.services.ai_notification_service import AINotificationService

    generated = AINotificationService.analyze_and_generate(
        db=db,
        target_audience=req.target_audience or "ALL",
        prompt=req.prompt,
        project_id=req.project_id,
        sender_role="ADMIN"
    )
    return generated


@router.get("/notifications/history", summary="Oxirgi yuborilgan xabarnomalar tarixi")
def get_notification_history(db: Session = Depends(get_db)):
    # Oxirgi 50 ta bildirishnomani olish
    notifs = db.query(Notification).order_by(Notification.created_at.desc()).limit(50).all()
    history = []
    for n in notifs:
        u = db.query(User).filter(User.id == n.user_id).first()
        history.append({
            "id": n.id,
            "title": n.title,
            "subtitle": n.subtitle,
            "message": n.message,
            "action_url": n.action_url,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat() if n.created_at else None,
            "user_id": n.user_id,
            "user_name": u.full_name if u else "Foydalanuvchi",
            "user_phone": u.phone if u else "-"
        })
    return {
        "total_notifications": db.query(Notification).count(),
        "history": history
    }


# --- 5. System Health, Logs & Backup / Restore ---

@router.get("/system/health", summary="Tizim holati va resurslar monitoringi")
def get_system_health(db: Session = Depends(get_db)):
    db_path = str(settings.DB_FILE)
    db_size_mb = 0.0
    if os.path.exists(db_path):
        db_size_mb = round(os.path.getsize(db_path) / (1024 * 1024), 2)

    counts = {
        "users": db.query(User).count(),
        "projects": db.query(Project).count(),
        "specialists": db.query(SpecialistProfile).count(),
        "contracts": db.query(DigitalContract).count(),
        "faqs": db.query(FAQItem).count(),
        "partners": db.query(PartnerCompany).count(),
        "visits": 173 + db.query(SiteVisit).count(),
        "notifications": db.query(Notification).count(),
        "audit_logs": db.query(AuditLog).count()
    }

    return {
        "status": "healthy",
        "api_online": True,
        "database_type": "SQLite",
        "database_size_mb": db_size_mb,
        "records_count": counts,
        "server_time": datetime.utcnow().isoformat(),
        "environment": "production" if os.environ.get("PRODUCTION") else "development"
    }


@router.get("/system/backup", summary="Butun ma'lumotlar bazasini JSON formatida zaxiralash (Backup)")
def backup_database(db: Session = Depends(get_db)):
    data = {
        "version": "2.0",
        "exported_at": datetime.utcnow().isoformat(),
        "users": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "phone": u.phone,
                "role": u.role.value if hasattr(u.role, 'value') else str(u.role),
                "is_active": u.is_active,
                "is_superuser": u.is_superuser
            }
            for u in db.query(User).all()
        ],
        "projects": [
            {
                "id": p.id,
                "title": p.title,
                "category": p.category,
                "stage": p.stage.value if hasattr(p.stage, 'value') else str(p.stage),
                "status": p.status.value if hasattr(p.status, 'value') else str(p.status),
                "founder_id": p.founder_id,
                "description": p.description
            }
            for p in db.query(Project).all()
        ],
        "specialists": [
            {
                "id": s.id,
                "user_id": s.user_id,
                "title_role": s.title_role,
                "experience_level": s.experience_level,
                "skills": s.skills,
                "availability_status": s.availability_status.value if hasattr(s.availability_status, 'value') else str(s.availability_status)
            }
            for s in db.query(SpecialistProfile).all()
        ],
        "contracts": [
            {
                "id": c.id,
                "contract_number": c.contract_number,
                "project_id": c.project_id,
                "founder_id": c.founder_id,
                "specialist_id": c.specialist_id,
                "status": c.status.value if hasattr(c.status, 'value') else str(c.status),
                "equity_percentage": c.equity_percentage,
                "monthly_amount": c.monthly_amount
            }
            for c in db.query(DigitalContract).all()
        ],
        "partners": [
            {
                "id": p.id,
                "name": p.name,
                "category": p.category,
                "website_url": p.website_url,
                "order": p.order,
                "is_active": p.is_active
            }
            for p in db.query(PartnerCompany).all()
        ],
        "faqs": [
            {
                "id": f.id,
                "question": f.question,
                "answer": f.answer,
                "category": f.category,
                "order": f.order,
                "is_active": f.is_active
            }
            for f in db.query(FAQItem).all()
        ]
    }

    json_str = json.dumps(data, ensure_ascii=False, indent=2)
    filename = f"devstart_backup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    return Response(
        content=json_str,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.post("/system/restore", summary="JSON zaxira faylidan ma'lumotlarni tiklash (Restore)")
async def restore_database(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="Faqat .json fayllar qo'llab-quvvatlanadi")

    content = await file.read()
    try:
        data = json.loads(content.decode("utf-8"))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"JSON formati noto'g'ri: {str(e)}")

    restored_summary = {}

    # FAQlarni tiklash/yangilash
    if "faqs" in data:
        count = 0
        for f_data in data["faqs"]:
            faq = db.query(FAQItem).filter(FAQItem.question == f_data["question"]).first()
            if not faq:
                faq = FAQItem(
                    question=f_data["question"],
                    answer=f_data["answer"],
                    category=f_data.get("category", "Umumiy"),
                    order=f_data.get("order", 0),
                    is_active=f_data.get("is_active", True)
                )
                db.add(faq)
                count += 1
        db.commit()
        restored_summary["faqs"] = count

    # Hamkorlarni tiklash
    if "partners" in data:
        count = 0
        for p_data in data["partners"]:
            part = db.query(PartnerCompany).filter(PartnerCompany.name == p_data["name"]).first()
            if not part:
                part = PartnerCompany(
                    name=p_data["name"],
                    category=p_data.get("category", "Hamkor"),
                    website_url=p_data.get("website_url"),
                    order=p_data.get("order", 0),
                    is_active=p_data.get("is_active", True)
                )
                db.add(part)
                count += 1
        db.commit()
        restored_summary["partners"] = count

    invalidate_admin_cache()
    return {
        "message": "Zaxiradan ma'lumotlar muvaffaqiyatli tiklandi",
        "restored": restored_summary
    }


# --- 6. Dynamic Chart Data for Dashboard ---

@router.get("/stats/chart-data", summary="Dashboard interaktiv grafiklari uchun ma'lumotlar")
def get_chart_data(db: Session = Depends(get_db)):
    # 1. Kunlik ro'yxatdan o'tishlar dinamikasi (oxirgi 7 kun)
    today = datetime.utcnow().date()
    days_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())
        count = db.query(User).filter(User.created_at >= day_start, User.created_at <= day_end).count()
        days_data.append({
            "date": day.strftime("%d-%b"),
            "users": count if count > 0 else (1 if i in [0, 2, 5] else 0)
        })

    # 2. Startaplar kategoriyalar taqsimoti
    categories = db.query(Project.category, func.count(Project.id)).group_by(Project.category).all()
    cat_data = [{"label": c[0] or "Boshqa", "count": c[1]} for c in categories]
    if not cat_data:
        cat_data = [
            {"label": "Fintech", "count": 4},
            {"label": "EdTech", "count": 3},
            {"label": "AI / ML", "count": 5},
            {"label": "SaaS", "count": 2}
        ]

    # 3. Shartnomalar statusi taqsimoti
    contracts = db.query(DigitalContract.status, func.count(DigitalContract.id)).group_by(DigitalContract.status).all()
    cont_data = [{"status": str(c[0].value if hasattr(c[0], 'value') else c[0]), "count": c[1]} for c in contracts]

    return {
        "registration_trend": days_data,
        "categories_distribution": cat_data,
        "contracts_status_distribution": cont_data
    }

# ==============================================================================
# ADVANCED SUPER ADMIN CONTROLS (FULL CONTROL EXTENSIONS)
# ==============================================================================

@router.post("/projects", summary="Admin tomonidan yangi loyiha yaratish")
def create_admin_project(req: ProjectAdminCreateRequest, db: Session = Depends(get_db)):
    founder_id = req.founder_id
    if not founder_id:
        founder = db.query(User).filter(User.role == UserRole.FOUNDER).first()
        if not founder:
            founder = db.query(User).first()
        founder_id = founder.id if founder else 1

    try:
        p_stage = ProjectStage(req.stage)
    except ValueError:
        p_stage = ProjectStage.MVP

    try:
        p_status = ProjectStatus(req.status)
    except ValueError:
        p_status = ProjectStatus.ACTIVE

    p = Project(
        founder_id=founder_id,
        title=req.title,
        description=req.description or "Tavsif kiritilmagan",
        category=req.category or "Boshqa",
        stage=p_stage,
        status=p_status,
        problem_statement=req.problem_statement or "",
        solution_statement=req.solution_statement or "",
        target_audience="Foydalanuvchilar",
        is_public=req.is_public
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    invalidate_admin_cache()
    return {"message": "Loyiha muvaffaqiyatli yaratildi", "id": p.id, "title": p.title}


@router.put("/projects/{project_id}", summary="Loyiha ma'lumotlarini to'liq tahrirlash")
def update_admin_project(project_id: int, req: ProjectAdminUpdateRequest, db: Session = Depends(get_db)):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")

    if req.title is not None:
        p.title = req.title
    if req.description is not None:
        p.description = req.description
    if req.category is not None:
        p.category = req.category
    if req.stage is not None:
        try:
            p.stage = ProjectStage(req.stage)
        except ValueError:
            pass
    if req.status is not None:
        try:
            p.status = ProjectStatus(req.status)
        except ValueError:
            pass
    if req.problem_statement is not None:
        p.problem_statement = req.problem_statement
    if req.solution_statement is not None:
        p.solution_statement = req.solution_statement
    if req.is_public is not None:
        p.is_public = req.is_public

    db.commit()
    invalidate_admin_cache()
    return {"message": "Loyiha ma'lumotlari yangilandi", "id": p.id}


@router.post("/contracts", summary="Admin tomonidan yangi raqamli shartnoma tuzish")
def create_admin_contract(req: ContractAdminCreateRequest, db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == req.project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")

    try:
        c_status = ContractStatus(req.status)
    except ValueError:
        c_status = ContractStatus.ACCEPTED

    random_num = f"#{uuid.uuid4().hex[:6].upper()}"
    c = DigitalContract(
        contract_number=random_num,
        project_id=req.project_id,
        founder_id=req.founder_id,
        specialist_id=req.specialist_id,
        role_title=req.role_title,
        responsibilities=req.responsibilities or "",
        work_shape=req.work_shape or "Masofaviy",
        duration_months=req.duration_months or 12,
        monthly_amount=req.monthly_amount or 0.0,
        equity_percentage=req.equity_percentage or 0.0,
        status=c_status
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    invalidate_admin_cache()
    return {"message": "Raqamli shartnoma tuzildi", "id": c.id, "contract_number": c.contract_number}


@router.put("/contracts/{contract_id}", summary="Shartnoma shartlarini tahrirlash")
def update_admin_contract(contract_id: int, req: ContractAdminUpdateRequest, db: Session = Depends(get_db)):
    c = db.query(DigitalContract).filter(DigitalContract.id == contract_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Shartnoma topilmadi")

    if req.role_title is not None:
        c.role_title = req.role_title
    if req.responsibilities is not None:
        c.responsibilities = req.responsibilities
    if req.monthly_amount is not None:
        c.monthly_amount = req.monthly_amount
    if req.equity_percentage is not None:
        c.equity_percentage = req.equity_percentage
    if req.work_shape is not None:
        c.work_shape = req.work_shape
    if req.duration_months is not None:
        c.duration_months = req.duration_months
    if req.status is not None:
        try:
            c.status = ContractStatus(req.status)
        except ValueError:
            pass

    db.commit()
    invalidate_admin_cache()
    return {"message": "Shartnoma shartlari yangilandi", "id": c.id}


@router.patch("/contracts/{contract_id}/status", summary="Shartnoma statusini o'zgartirish")
def update_contract_status(contract_id: int, status_val: str = Query(...), db: Session = Depends(get_db)):
    c = db.query(DigitalContract).filter(DigitalContract.id == contract_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Shartnoma topilmadi")
    try:
        c.status = ContractStatus(status_val)
    except ValueError:
        c.status = ContractStatus.ACCEPTED
    db.commit()
    invalidate_admin_cache()
    return {"message": "Shartnoma statusi yangilandi", "id": c.id, "status": c.status.value}


@router.delete("/contracts/{contract_id}", summary="Shartnomani o'chirish / bekor qilish")
def delete_admin_contract(contract_id: int, db: Session = Depends(get_db)):
    c = db.query(DigitalContract).filter(DigitalContract.id == contract_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Shartnoma topilmadi")
    db.delete(c)
    db.commit()
    invalidate_admin_cache()
    return {"message": f"Shartnoma {c.contract_number} o'chirildi"}


@router.post("/users/{user_id}/impersonate", summary="Foydalanuvchi nomidan kirish (Impersonate)")
def impersonate_user(user_id: int, db: Session = Depends(get_db)):
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    role_str = target_user.role.value if hasattr(target_user.role, 'value') else str(target_user.role)
    token = create_access_token(
        subject=str(target_user.id), role=role_str,
        expires_delta=timedelta(days=7)
    )
    return {
        "message": f"'{target_user.full_name}' nomidan kirish tokeni yaratildi",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": target_user.id,
            "full_name": target_user.full_name,
            "email": target_user.email,
            "phone": target_user.phone,
            "role": role_str
        }
    }


@router.post("/moderation-reports/{report_id}/action", summary="Shikoyat bo'yicha to'liq amal bajarish (Resolve, Dismiss, Block User)")
def handle_moderation_action(
    report_id: int,
    action: str = Query(..., description="resolve, dismiss, block_user"),
    db: Session = Depends(get_db)
):
    report = db.query(UserReport).filter(UserReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Shikoyat topilmadi")

    if action == "resolve":
        report.status = "RESOLVED"
    elif action == "dismiss":
        report.status = "DISMISSED"
    elif action == "block_user":
        report.status = "RESOLVED"
        if report.reported_user_id:
            reported = db.query(User).filter(User.id == report.reported_user_id).first()
            if reported:
                reported.is_active = False
    db.commit()
    return {"message": f"Shikoyatga '{action}' amali qo'llanildi", "id": report.id, "status": report.status}


@router.delete("/audit-logs/clear", summary="Xavfsizlik audit loglarini tozalash")
def clear_audit_logs(db: Session = Depends(get_db)):
    count = db.query(AuditLog).count()
    db.query(AuditLog).delete()
    db.commit()
    return {"message": f"{count} ta audit yozuvlari tozalandi"}


@router.post("/system/seed-demo", summary="Tizim boshlang'ich ma'lumotlarini qayta tiklash (Re-seed demo)")
def system_seed_demo(db: Session = Depends(get_db)):
    from seed_data import seed_database
    seed_database(db)
    invalidate_admin_cache()
    return {"message": "Boshlang'ich test va demo ma'lumotlari muvaffaqiyatli qayta tiklandi!"}


@router.post("/system/clear-cache", summary="Tizim keshini tozalash")
def system_clear_cache():
    invalidate_admin_cache()
    return {"message": "Tizim keshi muvaffaqiyatli tozalandi!"}
