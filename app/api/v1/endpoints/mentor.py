import json
from datetime import datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.project import Project, ProjectStatus, ProjectStage
from app.models.mentor import (
    MentorProfile,
    MentorshipSession,
    MentorActionItem,
    StartupEvaluation,
    SessionStatus,
    EvaluationVerdict,
    ActionItemStatus,
)
from app.services.security import decode_access_token
from app.config import settings

router = APIRouter()


# ---------------------------------------------------------
# PYDANTIC SCHEMAS
# ---------------------------------------------------------
class MentorProfileUpdateRequest(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    experience_years: Optional[float] = None
    expertise: Optional[List[str]] = None
    bio: Optional[str] = None
    hourly_rate: Optional[float] = None
    linkedin_url: Optional[str] = None
    telegram_url: Optional[str] = None
    calendar_url: Optional[str] = None


class MentorshipSessionCreateRequest(BaseModel):
    project_id: int
    topic: str = "Startap konsultatsiyasi va tahlili"
    meeting_date: str
    duration_minutes: int = 45
    meeting_link: Optional[str] = "https://meet.google.com/dev-start-mentor"
    founder_goals: Optional[str] = None


class MentorshipSessionNotesRequest(BaseModel):
    mentor_notes: str


class MentorActionItemCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None
    session_id: Optional[int] = None


class StartupEvaluationCreateRequest(BaseModel):
    team_score: float = Field(..., ge=1, le=10)
    market_score: float = Field(..., ge=1, le=10)
    product_score: float = Field(..., ge=1, le=10)
    business_score: float = Field(..., ge=1, le=10)
    verdict: EvaluationVerdict = EvaluationVerdict.NEEDS_MVP_REFINEMENT
    strengths: Optional[str] = None
    weaknesses: Optional[str] = None
    recommendations: Optional[str] = None


# ---------------------------------------------------------
# AUTH HELPER
# ---------------------------------------------------------
def get_current_mentor(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """Hozirgi tizimga kirgan mentor, menejer, dasturchi yoki super adminni aniqlash."""
    if authorization:
        token = authorization.replace("Bearer ", "").strip()
        payload = decode_access_token(token)
        if payload and payload.get("sub"):
            user = db.query(User).filter(User.id == int(payload.get("sub"))).first()
            if user:
                role_val = user.role.value if hasattr(user.role, 'value') else str(user.role)
                allowed_roles = ["MENTOR", "MANAGER", "ADMIN", "SUPER_ADMIN", "DEVELOPER", "SPECIALIST"]

                # 1. Super Admin tekshiruvi
                is_super = user.is_superuser or user.phone == "+998934472477" or role_val == "SUPER_ADMIN"
                user_email = (user.email or "").strip().lower()
                allowed_emails = [e.lower() for e in settings.ALLOWED_ADMIN_EMAILS if e]

                # 2. Mutaxassislar bo'limida ro'yxatdan o'tgan mutaxassislar tekshiruvi
                from app.models.user import SpecialistProfile
                is_specialist = False
                if user.id:
                    spec_profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == user.id).first()
                    if spec_profile or role_val in ["SPECIALIST", "MANAGER", "MENTOR"]:
                        is_specialist = True

                is_whitelisted = is_super or (user_email and user_email in allowed_emails) or is_specialist

                if (role_val in allowed_roles or is_super) and is_whitelisted:
                    return user
                else:
                    raise HTTPException(
                        status_code=403,
                        detail="Ushbu hisob mentor portaliga kirish huquqiga ega emas. Faqat Mutaxassislar bo'limidagi mutaxassislar va tasdiqlangan ma'murlar kira oladi."
                    )

    raise HTTPException(
        status_code=401,
        detail="Menejer portaliga kirish uchun avtorizatsiya talab etiladi. Iltimos, telefon raqami va parol bilan tizimga kiring."
    )


def _get_or_create_mentor_profile(db: Session, user: User) -> MentorProfile:
    profile = db.query(MentorProfile).filter(MentorProfile.user_id == user.id).first()
    if not profile:
        profile = MentorProfile(
            user_id=user.id,
            title="Senior Startup Advisor & Tech Lead",
            company="Plug and Play / Silicon Valley Mentor",
            experience_years=7.5,
            expertise=["Go-to-Market", "Product Management", "AI/ML Integration", "Pitching & Fundraising"],
            bio="10 dan ortiq muvaffaqiyatli startaplar va MVP loyihalariga maslahat bergan IT mentor.",
            hourly_rate=0.0,
            linkedin_url="https://linkedin.com/in/mentor-devstart",
            telegram_url="@devstart_mentor",
            calendar_url="https://calendly.com",
            rating=5.0,
            reviews_count=12
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


# ---------------------------------------------------------
# 1. MENTOR PROFILE & ME
# ---------------------------------------------------------
@router.get("/me", summary="Hozirgi mentor ma'lumotlari")
def get_mentor_me(
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    profile = _get_or_create_mentor_profile(db, current_user)
    expertise = profile.expertise if isinstance(profile.expertise, list) else []
    return {
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "phone": current_user.phone,
            "role": current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
        },
        "profile": {
            "id": profile.id,
            "title": profile.title,
            "company": profile.company,
            "experience_years": profile.experience_years,
            "expertise": expertise,
            "bio": profile.bio,
            "hourly_rate": profile.hourly_rate,
            "linkedin_url": profile.linkedin_url,
            "telegram_url": profile.telegram_url,
            "calendar_url": profile.calendar_url,
            "is_verified": profile.is_verified,
            "rating": profile.rating,
            "reviews_count": profile.reviews_count
        }
    }


@router.put("/profile", summary="Mentor profilini tahrirlash")
def update_mentor_profile(
    req: MentorProfileUpdateRequest,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    profile = _get_or_create_mentor_profile(db, current_user)
    if req.title is not None:
        profile.title = req.title.strip()
    if req.company is not None:
        profile.company = req.company.strip()
    if req.experience_years is not None:
        profile.experience_years = req.experience_years
    if req.expertise is not None:
        profile.expertise = req.expertise
    if req.bio is not None:
        profile.bio = req.bio
    if req.hourly_rate is not None:
        profile.hourly_rate = req.hourly_rate
    if req.linkedin_url is not None:
        profile.linkedin_url = req.linkedin_url
    if req.telegram_url is not None:
        profile.telegram_url = req.telegram_url
    if req.calendar_url is not None:
        profile.calendar_url = req.calendar_url

    db.commit()
    db.refresh(profile)
    return {"message": "Mentor profili muvaffaqiyatli saqlandi", "profile": profile.id}


# ---------------------------------------------------------
# 2. DASHBOARD KPI & STATS
# ---------------------------------------------------------
@router.get("/dashboard", summary="Mentor boshqaruv paneli statistikasi")
def get_mentor_dashboard(
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    profile = _get_or_create_mentor_profile(db, current_user)
    
    # 1. Loyihalar soni
    projects_count = db.query(Project).count()
    
    # 2. Sessiyalar statistikasi
    upcoming_sessions = db.query(MentorshipSession).filter(
        MentorshipSession.mentor_id == current_user.id,
        MentorshipSession.status.in_([SessionStatus.PENDING, SessionStatus.CONFIRMED])
    ).order_by(MentorshipSession.meeting_date.asc()).all()
    
    completed_sessions = db.query(MentorshipSession).filter(
        MentorshipSession.mentor_id == current_user.id,
        MentorshipSession.status == SessionStatus.COMPLETED
    ).count()
    
    # 3. Vazifalar (Action Items)
    pending_tasks = db.query(MentorActionItem).filter(
        MentorActionItem.mentor_id == current_user.id,
        MentorActionItem.status.in_([ActionItemStatus.TODO, ActionItemStatus.IN_PROGRESS])
    ).count()

    # Format recent sessions
    recent_sessions_data = []
    for s in upcoming_sessions[:5]:
        p = db.query(Project).filter(Project.id == s.project_id).first()
        f = db.query(User).filter(User.id == s.founder_id).first()
        recent_sessions_data.append({
            "id": s.id,
            "project_id": s.project_id,
            "project_title": p.title if p else "Loyiha",
            "founder_name": f.full_name if f else "Asoschi",
            "founder_email": f.email if f else "",
            "topic": s.topic,
            "meeting_date": s.meeting_date.isoformat(),
            "meeting_link": s.meeting_link,
            "status": s.status.value,
            "duration_minutes": s.duration_minutes
        })

    # Recent evaluations
    recent_evals = db.query(StartupEvaluation).filter(
        StartupEvaluation.mentor_id == current_user.id
    ).order_by(desc(StartupEvaluation.created_at)).limit(4).all()
    
    evals_data = []
    for ev in recent_evals:
        p = db.query(Project).filter(Project.id == ev.project_id).first()
        evals_data.append({
            "id": ev.id,
            "project_id": ev.project_id,
            "project_title": p.title if p else "Loyiha",
            "total_score": ev.total_score,
            "verdict": ev.verdict.value,
            "created_at": ev.created_at.isoformat()
        })

    return {
        "kpis": {
            "assigned_startups": projects_count,
            "upcoming_sessions": len(upcoming_sessions),
            "completed_sessions": completed_sessions,
            "pending_action_items": pending_tasks,
            "mentor_rating": profile.rating,
            "reviews_count": profile.reviews_count
        },
        "upcoming_sessions": recent_sessions_data,
        "recent_evaluations": evals_data
    }


# ---------------------------------------------------------
# 3. MENING STARTAPLARIM (PROJECTS)
# ---------------------------------------------------------
@router.get("/projects", summary="Startap loyihalari ro'yxati")
def get_mentor_projects(
    search: Optional[str] = None,
    stage: Optional[str] = None,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    query = db.query(Project)
    if search:
        s = f"%{search.strip().lower()}%"
        query = query.filter(Project.title.ilike(s) | Project.category.ilike(s))
    if stage and stage != "ALL":
        try:
            query = query.filter(Project.stage == ProjectStage(stage))
        except ValueError:
            pass

    projects = query.order_by(desc(Project.created_at)).all()
    res = []
    for p in projects:
        founder = db.query(User).filter(User.id == p.founder_id).first()
        
        # Check last evaluation
        latest_eval = db.query(StartupEvaluation).filter(
            StartupEvaluation.project_id == p.id
        ).order_by(desc(StartupEvaluation.created_at)).first()
        
        # Count action items
        tasks_count = db.query(MentorActionItem).filter(
            MentorActionItem.project_id == p.id
        ).count()
        done_tasks = db.query(MentorActionItem).filter(
            MentorActionItem.project_id == p.id,
            MentorActionItem.status == ActionItemStatus.DONE
        ).count()

        res.append({
            "id": p.id,
            "title": p.title,
            "category": p.category,
            "stage": p.stage.value if hasattr(p.stage, 'value') else str(p.stage),
            "status": p.status.value if hasattr(p.status, 'value') else str(p.status),
            "description": p.description,
            "problem_statement": p.problem_statement,
            "solution_statement": p.solution_statement,
            "founder": {
                "id": founder.id if founder else None,
                "full_name": founder.full_name if founder else "Noma'lum",
                "email": founder.email if founder else "",
                "phone": founder.phone if founder else ""
            },
            "evaluation": {
                "total_score": latest_eval.total_score if latest_eval else None,
                "verdict": latest_eval.verdict.value if latest_eval else None
            } if latest_eval else None,
            "action_items_progress": {
                "total": tasks_count,
                "done": done_tasks,
                "percent": int((done_tasks / tasks_count * 100)) if tasks_count > 0 else 0
            },
            "created_at": p.created_at.isoformat()
        })
    return res


@router.get("/projects/{project_id}", summary="Loyiha to'liq tahlili va diagnostikasi")
def get_mentor_project_detail(
    project_id: int,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")

    founder = db.query(User).filter(User.id == project.founder_id).first()
    
    # Sessions with this project
    sessions = db.query(MentorshipSession).filter(
        MentorshipSession.project_id == project_id
    ).order_by(desc(MentorshipSession.meeting_date)).all()
    
    sessions_data = []
    for s in sessions:
        sessions_data.append({
            "id": s.id,
            "topic": s.topic,
            "meeting_date": s.meeting_date.isoformat(),
            "status": s.status.value,
            "meeting_link": s.meeting_link,
            "duration_minutes": s.duration_minutes,
            "mentor_notes": s.mentor_notes,
            "founder_goals": s.founder_goals
        })

    # Action items for this project
    action_items = db.query(MentorActionItem).filter(
        MentorActionItem.project_id == project_id
    ).order_by(desc(MentorActionItem.created_at)).all()
    
    actions_data = []
    for item in action_items:
        actions_data.append({
            "id": item.id,
            "title": item.title,
            "description": item.description,
            "due_date": item.due_date.isoformat() if item.due_date else None,
            "status": item.status.value
        })

    # Evaluations
    evaluations = db.query(StartupEvaluation).filter(
        StartupEvaluation.project_id == project_id
    ).order_by(desc(StartupEvaluation.created_at)).all()
    
    evals_data = []
    for ev in evaluations:
        evals_data.append({
            "id": ev.id,
            "team_score": ev.team_score,
            "market_score": ev.market_score,
            "product_score": ev.product_score,
            "business_score": ev.business_score,
            "total_score": ev.total_score,
            "verdict": ev.verdict.value,
            "strengths": ev.strengths,
            "weaknesses": ev.weaknesses,
            "recommendations": ev.recommendations,
            "created_at": ev.created_at.isoformat()
        })

    return {
        "project": {
            "id": project.id,
            "title": project.title,
            "category": project.category,
            "stage": project.stage.value if hasattr(project.stage, 'value') else str(project.stage),
            "status": project.status.value if hasattr(project.status, 'value') else str(project.status),
            "description": project.description,
            "problem_statement": project.problem_statement,
            "solution_statement": project.solution_statement,
            "created_at": project.created_at.isoformat()
        },
        "founder": {
            "id": founder.id if founder else None,
            "full_name": founder.full_name if founder else "Noma'lum",
            "email": founder.email if founder else "",
            "phone": founder.phone if founder else ""
        },
        "sessions": sessions_data,
        "action_items": actions_data,
        "evaluations": evals_data
    }


# ---------------------------------------------------------
# 4. SESSIYALAR VA MASLAHAT KALENDARI
# ---------------------------------------------------------
@router.get("/sessions", summary="Maslahat sessiyalari ro'yxati")
def get_mentor_sessions(
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    query = db.query(MentorshipSession).filter(MentorshipSession.mentor_id == current_user.id)
    if status_filter and status_filter != "ALL":
        try:
            query = query.filter(MentorshipSession.status == SessionStatus(status_filter))
        except ValueError:
            pass

    sessions = query.order_by(desc(MentorshipSession.meeting_date)).all()
    res = []
    for s in sessions:
        p = db.query(Project).filter(Project.id == s.project_id).first()
        f = db.query(User).filter(User.id == s.founder_id).first()
        res.append({
            "id": s.id,
            "project_id": s.project_id,
            "project_title": p.title if p else "Loyiha",
            "founder_id": s.founder_id,
            "founder_name": f.full_name if f else "Asoschi",
            "founder_email": f.email if f else "",
            "topic": s.topic,
            "meeting_date": s.meeting_date.isoformat(),
            "duration_minutes": s.duration_minutes,
            "meeting_link": s.meeting_link,
            "status": s.status.value,
            "mentor_notes": s.mentor_notes,
            "founder_goals": s.founder_goals,
            "created_at": s.created_at.isoformat()
        })
    return res


@router.post("/sessions", summary="Yangi sessiya belgilash")
def create_mentorship_session(
    req: MentorshipSessionCreateRequest,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == req.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")

    try:
        meeting_dt = datetime.fromisoformat(req.meeting_date.replace("Z", "+00:00"))
    except Exception:
        meeting_dt = datetime.utcnow()

    session = MentorshipSession(
        mentor_id=current_user.id,
        founder_id=project.founder_id,
        project_id=project.id,
        topic=req.topic.strip(),
        meeting_date=meeting_dt,
        duration_minutes=req.duration_minutes,
        meeting_link=req.meeting_link or "https://meet.google.com/dev-start-mentor",
        founder_goals=req.founder_goals,
        status=SessionStatus.CONFIRMED
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"message": "Maslahat sessiyasi muvaffaqiyatli belgilandi", "session_id": session.id}


@router.patch("/sessions/{session_id}/status", summary="Sessiya holatini o'zgartirish")
def update_session_status(
    session_id: int,
    status_val: SessionStatus = Query(...),
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    s = db.query(MentorshipSession).filter(
        MentorshipSession.id == session_id,
        MentorshipSession.mentor_id == current_user.id
    ).first()
    if not s:
        raise HTTPException(status_code=404, detail="Sessiya topilmadi")

    s.status = status_val
    db.commit()
    return {"message": f"Sessiya holati '{status_val.value}' ga o'zgartirildi", "id": s.id}


@router.put("/sessions/{session_id}/notes", summary="Sessiya xulosasi va eslatmalarini saqlash")
def save_session_notes(
    session_id: int,
    req: MentorshipSessionNotesRequest,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    s = db.query(MentorshipSession).filter(
        MentorshipSession.id == session_id,
        MentorshipSession.mentor_id == current_user.id
    ).first()
    if not s:
        raise HTTPException(status_code=404, detail="Sessiya topilmadi")

    s.mentor_notes = req.mentor_notes
    db.commit()
    return {"message": "Mentor xulosalari saqlandi", "id": s.id}


@router.delete("/sessions/{session_id}", summary="Sessiyani bekor qilish / o'chirish")
def delete_mentorship_session(
    session_id: int,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    s = db.query(MentorshipSession).filter(
        MentorshipSession.id == session_id,
        MentorshipSession.mentor_id == current_user.id
    ).first()
    if not s:
        raise HTTPException(status_code=404, detail="Sessiya topilmadi")

    db.delete(s)
    db.commit()
    return {"message": "Sessiya muvaffaqiyatli o'chirildi"}


# ---------------------------------------------------------
# 5. ROADMAP VA VAZIFALAR (ACTION ITEMS)
# ---------------------------------------------------------
@router.post("/projects/{project_id}/action-items", summary="Startapga yangi vazifa/roadmap topshirig'i berish")
def create_action_item(
    project_id: int,
    req: MentorActionItemCreateRequest,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")

    due_dt = None
    if req.due_date:
        try:
            due_dt = datetime.fromisoformat(req.due_date.replace("Z", "+00:00"))
        except Exception:
            due_dt = None

    item = MentorActionItem(
        mentor_id=current_user.id,
        project_id=project_id,
        session_id=req.session_id,
        title=req.title.strip(),
        description=req.description,
        due_date=due_dt,
        status=ActionItemStatus.TODO
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"message": "Startap uchun vazifa belgilandi", "item_id": item.id}


@router.patch("/action-items/{item_id}/status", summary="Vazifa holatini yangilash")
def update_action_item_status(
    item_id: int,
    status_val: ActionItemStatus = Query(...),
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    item = db.query(MentorActionItem).filter(
        MentorActionItem.id == item_id,
        MentorActionItem.mentor_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Vazifa topilmadi")

    item.status = status_val
    db.commit()
    return {"message": f"Vazifa holati '{status_val.value}' ga o'zgartirildi", "id": item.id}


@router.delete("/action-items/{item_id}", summary="Vazifani o'chirish")
def delete_action_item(
    item_id: int,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    item = db.query(MentorActionItem).filter(
        MentorActionItem.id == item_id,
        MentorActionItem.mentor_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Vazifa topilmadi")

    db.delete(item)
    db.commit()
    return {"message": "Vazifa o'chirildi"}


# ---------------------------------------------------------
# 6. STARTAPLARNI BAHOLASH (EVALUATION & DIAGNOSTICS)
# ---------------------------------------------------------
@router.post("/projects/{project_id}/evaluate", summary="Startapni baholash va ekspert xulosasi berish")
def evaluate_startup(
    project_id: int,
    req: StartupEvaluationCreateRequest,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Loyiha topilmadi")

    # Calculate average total score
    total = round((req.team_score + req.market_score + req.product_score + req.business_score) / 4.0, 1)

    eval_record = StartupEvaluation(
        mentor_id=current_user.id,
        project_id=project_id,
        team_score=req.team_score,
        market_score=req.market_score,
        product_score=req.product_score,
        business_score=req.business_score,
        total_score=total,
        verdict=req.verdict,
        strengths=req.strengths,
        weaknesses=req.weaknesses,
        recommendations=req.recommendations
    )
    db.add(eval_record)
    db.commit()
    db.refresh(eval_record)
    return {
        "message": f"'{project.title}' startapi muvaffaqiyatli baholandi (Ball: {total}/10)",
        "evaluation_id": eval_record.id,
        "total_score": total,
        "verdict": eval_record.verdict.value
    }


# ---------------------------------------------------------
# 7. MENTOR XABARNOMALARI VA AI TAHLIL BILAN YUBORISH
# ---------------------------------------------------------

class MentorNotificationSendRequest(BaseModel):
    title: str
    message: str
    subtitle: Optional[str] = "Mentor Xabari"
    action_url: Optional[str] = None
    project_id: Optional[int] = None
    recipient_user_id: Optional[int] = None
    target_all_mentees: Optional[bool] = False


class MentorAIGenerateRequest(BaseModel):
    project_id: Optional[int] = None
    prompt: Optional[str] = None


@router.get("/notifications/recipients", summary="Mentor xabar yuborishi mumkin bo'lgan startaplar va asoschilar")
def get_mentor_recipients(
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    projects = db.query(Project).all()
    recipients = []
    for p in projects:
        founder = p.founder
        recipients.append({
            "project_id": p.id,
            "project_title": getattr(p, "title", "Startap"),
            "category": getattr(p, "category", "IT"),
            "stage": getattr(p, "stage", "G'oya"),
            "founder_id": p.founder_id,
            "founder_name": founder.full_name if founder else "Asoschi",
            "founder_phone": founder.phone if founder else "-",
            "has_fcm": bool(founder and founder.fcm_token)
        })
    return recipients


@router.post("/notifications/ai-generate", summary="AI orqali mentor maslahati/xabarnomasini tuzish")
def generate_mentor_ai_notification(
    req: MentorAIGenerateRequest,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    from app.services.ai_notification_service import AINotificationService

    generated = AINotificationService.analyze_and_generate(
        db=db,
        target_audience="FOUNDER",
        prompt=req.prompt,
        project_id=req.project_id,
        sender_role="MENTOR"
    )
    return generated


@router.post("/notifications/send", summary="Startap asoschisi yoki barcha mentilarga xabarnoma (va Firebase Push) yuborish")
def send_mentor_notification(
    req: MentorNotificationSendRequest,
    current_user: User = Depends(get_current_mentor),
    db: Session = Depends(get_db)
):
    from app.services.ai_notification_service import AINotificationService

    target_user_ids = []
    if req.recipient_user_id:
        target_user_ids.append(req.recipient_user_id)
    elif req.project_id:
        p = db.query(Project).filter(Project.id == req.project_id).first()
        if p and p.founder_id:
            target_user_ids.append(p.founder_id)
    elif req.target_all_mentees:
        # Barcha startap asoschilariga
        founders = db.query(User).filter(User.role == UserRole.FOUNDER, User.is_active == True).all()
        target_user_ids = [u.id for u in founders]

    if not target_user_ids:
        raise HTTPException(
            status_code=400,
            detail="Xabarnoma yuboriladigan loyiha yoki foydalanuvchi tanlanmadi."
        )

    action_url = req.action_url
    if not action_url and req.project_id:
        action_url = f"/projects/{req.project_id}"

    result = AINotificationService.send_broadcast(
        db=db,
        title=req.title,
        message=req.message,
        subtitle=req.subtitle or f"Mentor: {current_user.full_name}",
        action_url=action_url or "/projects",
        sender_id=current_user.id,
        specific_user_ids=target_user_ids
    )

    # =========================================================================
    # Telegram Support Bot (@devstartbridgesupportbot) ga xabarni yetkazish:
    # Format:
    # [mentor ismi]
    #
    # Assalomu alaykum "foydalanuvchi nomi".
    # DevstartBridgega xush kelibsiz.
    #
    # [mentor texti]
    # =========================================================================
    try:
        from app.services.telegram_bot import TelegramBotService
        from app.models.support import SupportMessage
        from app.models.payment import PaymentOrder

        mentor_name = current_user.full_name or "DevStartBridge Mentori"
        mentor_raw_text = req.message.strip()

        # Telegramdagi mavjud faol chat_id lar (fallback uchun)
        active_chats = [
            row[0] for row in db.query(SupportMessage.chat_id)
            .order_by(SupportMessage.id.desc())
            .distinct()
            .limit(10)
            .all()
        ]

        tg_sent_count = 0
        for uid in target_user_ids:
            target_user = db.query(User).filter(User.id == uid).first()
            if not target_user:
                continue
            user_name = target_user.full_name or target_user.first_name or "foydalanuvchi"

            tg_formatted_text = (
                f"{mentor_name}\n\n"
                f'Assalomu alaykum "{user_name}".\n'
                f"DevstartBridgega xush kelibsiz.\n\n"
                f"{mentor_raw_text}"
            )

            # Foydalanuvchining Telegram chat_id sini aniqlash
            user_chat_ids = set()
            if target_user.telegram_handle:
                clean_handle = target_user.telegram_handle.lstrip('@').lower()
                supp_chats = db.query(SupportMessage.chat_id).filter(
                    SupportMessage.username.ilike(clean_handle)
                ).all()
                for sc in supp_chats:
                    if sc[0]:
                        user_chat_ids.add(str(sc[0]))

            po_chats = db.query(PaymentOrder.telegram_chat_id).filter(
                PaymentOrder.user_id == target_user.id,
                PaymentOrder.telegram_chat_id != None
            ).all()
            for pc in po_chats:
                if pc[0]:
                    user_chat_ids.add(str(pc[0]))

            # Agar bu foydalanuvchining shaxsiy Telegram chat_id si topilmasa,
            # Telegram Support Botning faol chatlariga (masalan 7953142617) yuboriladi
            if not user_chat_ids and active_chats:
                for ac in active_chats:
                    user_chat_ids.add(str(ac))

            for cid in user_chat_ids:
                try:
                    # 1. DB ga SupportMessage sifatida saqlash (Admin va Mentor support panelida chiqadi)
                    supp_msg = SupportMessage(
                        chat_id=cid,
                        first_name=mentor_name,
                        sender_type="admin",
                        text=tg_formatted_text,
                        status="in_progress",
                        is_read=True,
                        admin_id=current_user.id
                    )
                    db.add(supp_msg)
                    db.commit()

                    # 2. Telegram Support Bot orqali foydalanuvchi Telegramiga to'g'ridan-to'g'ri yuborish
                    TelegramBotService.send_telegram_message(
                        chat_id=cid,
                        text=tg_formatted_text,
                        parse_mode=None
                    )
                    tg_sent_count += 1
                except Exception as tg_err:
                    logger.warning(f"Telegram Support Botga yuborishda xatolik (chat_id={cid}): {tg_err}")

        result["telegram_support_sent_count"] = tg_sent_count
    except Exception as e:
        logger.warning(f"Telegram Support Bot bildirishnoma integratsiyasida xatolik: {e}")

    return result

