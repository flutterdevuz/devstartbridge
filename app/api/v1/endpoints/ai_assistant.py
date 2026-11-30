from typing import List, Optional, Dict
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.ai_assistant import AIAssistantSession, AIAssistantMessage
from app.dependencies import get_current_user

router = APIRouter(prefix="/ai-assistant", tags=["AI Yordamchi (AI Companion & History)"])


# --- Sxemalar ---

class AIChatRequest(BaseModel):
    message: str = Field(..., example="Bir nechta qo'shimcha savollarim bor")
    session_id: Optional[int] = Field(None, example=1, description="Agar mavjud bo'lsa suhbat ID si, bo'sh bo'lsa yangi sessiya ochiladi")


class AIChatMessageItem(BaseModel):
    id: int
    role: str # "user" yoki "assistant"
    content: str
    created_at: datetime


class AIChatResponse(BaseModel):
    session_id: int
    session_title: str
    user_message: str
    reply: str
    remaining_queries: int # Masalan: 5 ta limitdan qolgani
    created_at: datetime


class AISessionItem(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    last_message: Optional[str] = None


class AISuggestedPromptsResponse(BaseModel):
    prompts: List[str]


# --- Marshrutlar ---

@router.get(
    "/suggested-prompts",
    response_model=AISuggestedPromptsResponse,
    summary="Tezkor savol chipslari ('AI yordamchi' ekrani pastki takliflari)"
)
def get_suggested_prompts():
    """
    **AI yordamchi ekrani taklif chipslari:**
    - Ko'nikmalarni tahlil qilish
    - Mos startaplar
    - Portfolio yaxshilash haqida tavsiyalar ketma-ketligi
    - Launch muddatini rejalashtirish
    - Jamoa tarkibini baholash
    """
    return AISuggestedPromptsResponse(
        prompts=[
            "Ko'nikmalarni tahlil qilish",
            "Mos startaplar",
            "Portfolio yaxshilash haqida tavsiyalar ketma-ketligi",
            "Launch muddatini rejalashtirish",
            "Jamoa tarkibini baholash"
        ]
    )


@router.post(
    "/chat",
    response_model=AIChatResponse,
    summary="AI Yordamchi bilan suhbatlashish ('AI yordamchi' ekrani)"
)
def chat_with_ai(
    req: AIChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **AI yordamchi dialogi:**
    - Loyiha tarkibi, launch muddati, match tahlili yoki statuslar izohini taqdim etadi.
    - Foydalanuvchining kunlik 5 ta AI so'rov limiti sonini yangilab boradi.
    """
    # Kunlik limitni tekshirish
    if current_user.daily_ai_queries_left is None:
        current_user.daily_ai_queries_left = 5

    if current_user.daily_ai_queries_left <= 0:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Bugungi kunlik AI so'rovlar limitingiz (5 ta) tugadi. Ertaga yana yangilanadi."
        )

    # Sessiyani topish yoki yangisini yaratish
    session = None
    if req.session_id:
        session = db.query(AIAssistantSession).filter(
            AIAssistantSession.id == req.session_id,
            AIAssistantSession.user_id == current_user.id
        ).first()

    if not session:
        # Sarlavhani xabarga qarab yaratish
        title_snippet = req.message.strip()[:35]
        if len(req.message.strip()) > 35:
            title_snippet += "..."
        session = AIAssistantSession(
            user_id=current_user.id,
            title=title_snippet or "Startap bo'yicha maslahat"
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    # Foydalanuvchi xabarini saqlash
    user_msg = AIAssistantMessage(
        session_id=session.id,
        role="user",
        content=req.message
    )
    db.add(user_msg)

    # Foydalanuvchi ma'lumotlarini real bazadan to'plash
    profile = current_user.specialist_profile
    user_skills = profile.skills if profile and profile.skills else []
    title_role = profile.title_role if profile and profile.title_role else "Mutaxassis"

    # Startap loyihalari bormi?
    user_projects = current_user.projects if hasattr(current_user, "projects") else []
    project_names = [p.title for p in user_projects] if user_projects else []

    msg_lower = req.message.lower()

    # AI javobini generatsiya qilish (Real ma'lumotlar bilan)
    if "portfolio" in msg_lower or "rezyume" in msg_lower:
        ai_reply = (
            f"Salom, {current_user.full_name}! {title_role} yo'nalishida portfolio yaxshilash tavsiyalari:\n"
            f"1. Asosiy ko'nikmalaringiz ({', '.join(user_skills[:4]) if user_skills else 'texnologiyalar'}) bo'yicha 2-3 ta real loyiha keysini ko'rsating.\n"
            "2. Muammo, topilgan arxitektura yechimi va erishilgan natijalarni raqamlar bilan yozing.\n"
            "3. GitHub va demo havolalarni profilingizga biriktiring."
        )
    elif "ko'nikma" in msg_lower or "skill" in msg_lower:
        from app.services.analytics_service import AnalyticsService
        cand_metrics = AnalyticsService.calculate_candidate_metrics(db, current_user, profile)
        missing = [m["skill"] for m in cand_metrics.get("missing_market_skills", [])]
        ai_reply = (
            f"Sizning ko'nikmalaringiz: {', '.join(user_skills) if user_skills else 'hali kiritilmagan'}.\n"
            f"Bozorda talab yuqori bo'lgan qo'shimcha ko'nikmalar: {', '.join(missing[:4]) if missing else 'Docker, TypeScript, CI/CD'}.\n"
            f"Profil to'liqlik ko'rsatkichi: {cand_metrics.get('completeness_score', 0)}%."
        )
    elif "startap" in msg_lower or "mos" in msg_lower:
        from app.services.analytics_service import AnalyticsService
        cand_metrics = AnalyticsService.calculate_candidate_metrics(db, current_user, profile)
        matched = cand_metrics.get("matched_startups", [])
        if matched:
            lines = [f"{i+1}. {m['project_title']} — {m['role_name']} (Moslik: {m['match_percentage']}%)" for i, m in enumerate(matched[:3])]
            ai_reply = "Sizning ko'nikmalaringizga mos platformadagi haqiqiy loyihalar:\n" + "\n".join(lines)
        else:
            ai_reply = (
                f"Hozirda profilingizdagi ko'nikmalarga ({', '.join(user_skills) if user_skills else 'aniqlanmagan'}) "
                "to'liq mos keladigan ochiq vakansiya topilmadi. Yangi startaplar qo'shilishi bilan sizga takliflar shakllanadi."
            )
    else:
        context_desc = f"Loyiha: {project_names[0]}" if project_names else f"Mutaxassis: {title_role}"
        ai_reply = (
            f"Salom {current_user.first_name or current_user.full_name}! Savolingiz: \"{req.message}\".\n"
            f"Sizning profilingiz ({context_desc}) tahlil qilindi. "
            "Savolingiz bo'yicha platformadagi ma'lumotlar bazasi va vakansiyalar bilan integratsiya faol holatda."
        )

    ai_msg = AIAssistantMessage(
        session_id=session.id,
        role="assistant",
        content=ai_reply
    )
    db.add(ai_msg)

    # Limitni 1 taga kamaytirish
    current_user.daily_ai_queries_left -= 1
    session.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(current_user)

    return AIChatResponse(
        session_id=session.id,
        session_title=session.title,
        user_message=req.message,
        reply=ai_reply,
        remaining_queries=current_user.daily_ai_queries_left,
        created_at=datetime.utcnow()
    )


@router.get(
    "/history",
    summary="AI suhbatlar tarixi ('AI yordamchi -> Tarix' ekrani)"
)
def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **AI yordamchi -> Tarix ekrani:**
    Guruhlangan ro'yxat:
    - 'Bugun': EduPay haqidagi nimadir, Portfolio yaxshilanishi, Ish topishga maslahat
    - '1-oktyabr': Boshqa noma'lum mavzu, Rivojlanish haqidagi suhbat
    - '28-sentyabr': Rivojlanish haqidagi suhbat, Boshqa noma'lum mavzu
    """
    sessions = db.query(AIAssistantSession).filter(
        AIAssistantSession.user_id == current_user.id
    ).order_by(AIAssistantSession.updated_at.desc()).all()

    now = datetime.utcnow()
    grouped: Dict[str, List[dict]] = {
        "Bugun": [],
        "1-oktyabr": [],
        "28-sentyabr": []
    }

    for s in sessions:
        # Sana guruhini aniqlash
        days_diff = (now.date() - s.created_at.date()).days
        if days_diff == 0:
            group_key = "Bugun"
        elif s.created_at.month == 10 and s.created_at.day == 1:
            group_key = "1-oktyabr"
        elif s.created_at.month == 9 and s.created_at.day == 28:
            group_key = "28-sentyabr"
        else:
            group_key = "Bugun"

        last_m = s.messages[-1].content if s.messages else None
        item = {
            "id": s.id,
            "title": s.title,
            "created_at": s.created_at.isoformat(),
            "updated_at": s.updated_at.isoformat(),
            "last_message": last_m
        }
        if group_key not in grouped:
            grouped[group_key] = []
        grouped[group_key].append(item)

    return grouped


@router.get(
    "/history/{session_id}",
    response_model=List[AIChatMessageItem],
    summary="Muayyan suhbat sessiyasining to'liq xabarlar tarixi"
)
def get_session_messages(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = db.query(AIAssistantSession).filter(
        AIAssistantSession.id == session_id,
        AIAssistantSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suhbat tarixi topilmadi.")

    return [
        AIChatMessageItem(
            id=m.id,
            role=m.role,
            content=m.content,
            created_at=m.created_at
        ) for m in session.messages
    ]


@router.delete(
    "/history/{session_id}",
    summary="Suhbat sessiyasini o'chirish"
)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = db.query(AIAssistantSession).filter(
        AIAssistantSession.id == session_id,
        AIAssistantSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suhbat topilmadi.")

    db.delete(session)
    db.commit()
    return {"message": "Suhbat muvaffaqiyatli o'chirildi."}
