import re
import secrets
from datetime import datetime, timedelta
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.presentation import Presentation
from app.dependencies import get_current_user, get_current_user_optional
from app.schemas.presentation import (
    GeneratePresentationRequest,
    PresentationResponse,
    UpdatePresentationRequest,
    RewriteSlideRequest,
    RewriteSlideResponse,
    SharePresentationRequest,
    SharePresentationResponse,
)
from app.services.pitch_deck_generator import PitchDeckGenerator
from app.services.pptx_exporter import PptxExporter
from app.services.pdf_exporter import PdfExporter

router = APIRouter(prefix="/presentations", tags=["Taqdimot & Pitch Deck Engine"])


@router.post("/generate", response_model=PresentationResponse)
def generate_presentation(
    payload: GeneratePresentationRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """Yangi 16:9 professional Pitch Deck yaratish (AI generator)."""
    # 1. Slaydlarni qat'iy JSON sxemasida generatsiya qilish
    generated = PitchDeckGenerator.generate(payload)

    # 2. Agar foydalanuvchi tizimga kirgan bo'lsa, DBga saqlaymiz, aks holda default user (id=1) yoki vaqtincha
    owner_id = current_user.id if current_user else 1

    pres = Presentation(
        owner_id=owner_id,
        project_id=payload.project_id,
        title=generated["title"],
        theme=generated["theme"],
        language=generated["language"],
        audience=generated["audience"],
        data=generated,
        share_token=secrets.token_urlsafe(16),
        is_public=False,
        views_count=0,
    )
    db.add(pres)
    db.commit()
    db.refresh(pres)

    return PresentationResponse(
        id=pres.id,
        uuid=pres.uuid,
        title=pres.title,
        theme=pres.theme,
        language=pres.language,
        audience=pres.audience,
        slides=pres.data.get("slides", []),
        share_token=pres.share_token,
        share_url=f"/p/{pres.share_token}",
        views_count=pres.views_count,
        created_at=pres.created_at,
        updated_at=pres.updated_at,
    )


@router.get("/{id}", response_model=PresentationResponse)
def get_presentation(
    id: int,
    db: Session = Depends(get_db),
) -> Any:
    """Prezentatsiya tafsilotlarini olish."""
    pres = db.query(Presentation).filter(Presentation.id == id).first()
    if not pres:
        raise HTTPException(status_code=404, detail="Prezentatsiya topilmadi")

    return PresentationResponse(
        id=pres.id,
        uuid=pres.uuid,
        title=pres.title,
        theme=pres.theme,
        language=pres.language,
        audience=pres.audience,
        slides=pres.data.get("slides", []),
        share_token=pres.share_token,
        share_url=f"/p/{pres.share_token}",
        views_count=pres.views_count,
        created_at=pres.created_at,
        updated_at=pres.updated_at,
    )


@router.put("/{id}", response_model=PresentationResponse)
def update_presentation(
    id: int,
    payload: UpdatePresentationRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """Prezentatsiyani tahrirlash va saqlash."""
    pres = db.query(Presentation).filter(Presentation.id == id).first()
    if not pres:
        raise HTTPException(status_code=404, detail="Prezentatsiya topilmadi")

    if payload.title:
        pres.title = payload.title
    if payload.theme:
        pres.theme = payload.theme

    # Ma'lumotlarni yangilash
    pres_data = dict(pres.data)
    pres_data["title"] = pres.title
    pres_data["theme"] = pres.theme
    pres_data["slides"] = payload.slides
    pres.data = pres_data
    pres.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(pres)

    return PresentationResponse(
        id=pres.id,
        uuid=pres.uuid,
        title=pres.title,
        theme=pres.theme,
        language=pres.language,
        audience=pres.audience,
        slides=pres.data.get("slides", []),
        share_token=pres.share_token,
        share_url=f"/p/{pres.share_token}",
        views_count=pres.views_count,
        created_at=pres.created_at,
        updated_at=pres.updated_at,
    )


@router.post("/rewrite", response_model=RewriteSlideResponse)
def rewrite_slide_text(payload: RewriteSlideRequest) -> Any:
    """AI yordamida matnni qayta yozish (qisqartirish, kuchaytirish, tarjima)."""
    return PitchDeckGenerator.rewrite(payload)


@router.post("/{id}/export/pptx")
def export_presentation_pptx(
    id: int,
    db: Session = Depends(get_db),
):
    """Mavjud prezentatsiyani 16:9 PPTX fayl qilib yuklab olish."""
    pres = db.query(Presentation).filter(Presentation.id == id).first()
    if not pres:
        raise HTTPException(status_code=404, detail="Prezentatsiya topilmadi")

    stream = PptxExporter.export(pres.data)
    safe_title = re.sub(r'[^a-zA-Z0-9_\-]', '_', pres.title).strip('_') or "Pitch_Deck"
    filename = f"{safe_title}.pptx"

    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/export/pptx")
def export_raw_pptx(payload: dict):
    """To'g'ridan-to'g'ri JSON prezentatsiya ma'lumotlaridan PPTX yaratish."""
    stream = PptxExporter.export(payload)
    raw_title = payload.get("title", "Pitch_Deck")
    safe_title = re.sub(r'[^a-zA-Z0-9_\-]', '_', raw_title).strip('_') or "Pitch_Deck"
    filename = f"{safe_title}.pptx"

    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{id}/export/pdf")
def export_presentation_pdf(
    id: int,
    db: Session = Depends(get_db),
):
    """Mavjud prezentatsiyani 16:9 PDF fayl qilib yuklab olish."""
    pres = db.query(Presentation).filter(Presentation.id == id).first()
    if not pres:
        raise HTTPException(status_code=404, detail="Prezentatsiya topilmadi")

    stream = PdfExporter.export(pres.data)
    safe_title = re.sub(r'[^a-zA-Z0-9_\-]', '_', pres.title).strip('_') or "Pitch_Deck"
    filename = f"{safe_title}.pdf"

    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/export/pdf")
def export_raw_pdf(payload: dict):
    """To'g'ridan-to'g'ri JSON prezentatsiya ma'lumotlaridan PDF yaratish."""
    stream = PdfExporter.export(payload)
    raw_title = payload.get("title", "Pitch_Deck")
    safe_title = re.sub(r'[^a-zA-Z0-9_\-]', '_', raw_title).strip('_') or "Pitch_Deck"
    filename = f"{safe_title}.pdf"

    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{id}/share", response_model=SharePresentationResponse)
def share_presentation_to_investor(
    id: int,
    payload: SharePresentationRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """Investorga maxfiy havola orqali ulashish."""
    pres = db.query(Presentation).filter(Presentation.id == id).first()
    if not pres:
        raise HTTPException(status_code=404, detail="Prezentatsiya topilmadi")

    if not pres.share_token:
        pres.share_token = secrets.token_urlsafe(16)

    pres.is_public = True
    if payload.expires_in_days:
        pres.expires_at = datetime.utcnow() + timedelta(days=payload.expires_in_days)
    else:
        pres.expires_at = None

    db.commit()
    db.refresh(pres)

    return SharePresentationResponse(
        share_token=pres.share_token,
        share_url=f"/p/{pres.share_token}",
        is_public=pres.is_public,
        views_count=pres.views_count,
        expires_at=pres.expires_at,
    )


@router.get("/shared/{token}", response_model=PresentationResponse)
def view_shared_presentation(
    token: str,
    db: Session = Depends(get_db),
) -> Any:
    """Investor uchun maxfiy havola orqali o'qish (ochilganda ko'rilganlik soni oshadi)."""
    pres = db.query(Presentation).filter(Presentation.share_token == token).first()
    if not pres or not pres.is_public:
        raise HTTPException(status_code=404, detail="Ulashilgan prezentatsiya topilmadi yoki yopilgan")

    if pres.expires_at and pres.expires_at < datetime.utcnow():
        raise HTTPException(status_code=410, detail="Ulashilgan havolaning amal qilish muddati tugagan")

    # Ko'rilganlik sonini oshiramiz
    pres.views_count += 1
    db.commit()

    return PresentationResponse(
        id=pres.id,
        uuid=pres.uuid,
        title=pres.title,
        theme=pres.theme,
        language=pres.language,
        audience=pres.audience,
        slides=pres.data.get("slides", []),
        share_token=pres.share_token,
        share_url=f"/p/{pres.share_token}",
        views_count=pres.views_count,
        created_at=pres.created_at,
        updated_at=pres.updated_at,
    )
