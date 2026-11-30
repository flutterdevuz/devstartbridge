import os
import uuid
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.design import Design, DesignAsset
from app.models.user import User
from app.schemas.design import (
    CreateDesignRequest,
    UpdateDesignRequest,
    ExportDesignRequest,
    DesignResponse,
    DesignListItemResponse,
    GenerateAiPresentationRequest,
    AiPresentationResponse,
)
from app.services.design_exporter import export_design_document
from app.services.presentation_ai_generator import PresentationAIGenerator

router = APIRouter(prefix="/editor", tags=["Dizayn Muharriri (DevStudio Editor)"])

# Papkalar
UPLOADS_DIR = Path("uploads")
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR = Path("exports")
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================================
# PRESET O'LCHAMLAR VA 10 TA RASMIY SHABLON
# ============================================================================

PRESETS = {
    "presentation": (1920, 1080),
    "instagram_post": (1080, 1080),
    "instagram_story": (1080, 1920),
    "a4": (1240, 1754),
    "youtube_thumbnail": (1280, 720),
}


def get_default_blank_document(title: str, width: int, height: int, owner_id: int) -> dict:
    """Bo'sh dizayn hujjati yaratish."""
    return {
        "id": f"des_{uuid.uuid4().hex[:12]}",
        "title": title,
        "ownerId": owner_id,
        "width": width,
        "height": height,
        "pages": [
            {
                "id": "page_1",
                "background": {
                    "type": "gradient",
                    "color": "#0F172A",
                    "gradient": ["#0F172A", "#1E293B"],
                    "imageUrl": None,
                },
                "elements": [
                    {
                        "id": "el_heading_1",
                        "type": "text",
                        "x": width * 0.1,
                        "y": height * 0.2,
                        "width": width * 0.8,
                        "height": 100,
                        "rotation": 0.0,
                        "opacity": 1.0,
                        "locked": false,
                        "zIndex": 1,
                        "props": {
                            "text": title,
                            "fontSize": int(width * 0.035),
                            "color": "#FFFFFF",
                            "bold": True,
                            "align": "left",
                        },
                    },
                    {
                        "id": "el_subheading_1",
                        "type": "text",
                        "x": width * 0.1,
                        "y": height * 0.35,
                        "width": width * 0.7,
                        "height": 60,
                        "rotation": 0.0,
                        "opacity": 0.8,
                        "locked": false,
                        "zIndex": 2,
                        "props": {
                            "text": "Yangi g'oya va startap loyihasi taqdimoti",
                            "fontSize": int(width * 0.018),
                            "color": "#94A3B8",
                            "bold": False,
                            "align": "left",
                        },
                    },
                ],
            }
        ],
        "createdAt": datetime.utcnow().isoformat(),
        "updatedAt": datetime.utcnow().isoformat(),
        "version": 1,
    }


def get_built_in_templates() -> List[dict]:
    """10 ta o'zimizning professional startap shablonlari."""
    return [
        {
            "title": "Startap Pitch Deck: Muammo va Yechim",
            "category": "Pitch Deck",
            "width": 1920,
            "height": 1080,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#0F172A", "#1E293B"]},
                    "elements": [
                        {
                            "id": "badge_1",
                            "type": "shape",
                            "x": 120,
                            "y": 100,
                            "width": 200,
                            "height": 44,
                            "zIndex": 1,
                            "props": {"shapeType": "rounded_rectangle", "fillColor": "#7D2AE8", "cornerRadius": 22},
                        },
                        {
                            "id": "badge_text",
                            "type": "text",
                            "x": 140,
                            "y": 110,
                            "width": 160,
                            "height": 30,
                            "zIndex": 2,
                            "props": {"text": "• STARTUP PITCH", "fontSize": 14, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "title_main",
                            "type": "text",
                            "x": 120,
                            "y": 180,
                            "width": 1100,
                            "height": 120,
                            "zIndex": 3,
                            "props": {"text": "Bozordagi Asosiy Muammo va Bizning Yechim", "fontSize": 48, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "card_left",
                            "type": "shape",
                            "x": 120,
                            "y": 340,
                            "width": 780,
                            "height": 520,
                            "zIndex": 4,
                            "props": {"shapeType": "rounded_rectangle", "fillColor": "#1E293B", "borderColor": "#EF4444", "borderWidth": 2, "cornerRadius": 20},
                        },
                        {
                            "id": "card_left_title",
                            "type": "text",
                            "x": 160,
                            "y": 380,
                            "width": 700,
                            "height": 50,
                            "zIndex": 5,
                            "props": {"text": "⚠️ Mavjud Muammo", "fontSize": 28, "color": "#EF4444", "bold": True},
                        },
                        {
                            "id": "card_left_desc",
                            "type": "text",
                            "x": 160,
                            "y": 450,
                            "width": 700,
                            "height": 200,
                            "zIndex": 6,
                            "props": {"text": "1. Jarayonlarning ortiqcha sekinligi va byurokratiya.\n2. Malakali kadrlarni topishdagi qiyinchiliklar.\n3. Moliyaviy va operatsion xarajatlarning yuqoriligi.", "fontSize": 20, "color": "#CBD5E1"},
                        },
                        {
                            "id": "card_right",
                            "type": "shape",
                            "x": 960,
                            "y": 340,
                            "width": 840,
                            "height": 520,
                            "zIndex": 7,
                            "props": {"shapeType": "rounded_rectangle", "fillColor": "#1E293B", "borderColor": "#10B981", "borderWidth": 2, "cornerRadius": 20},
                        },
                        {
                            "id": "card_right_title",
                            "type": "text",
                            "x": 1000,
                            "y": 380,
                            "width": 760,
                            "height": 50,
                            "zIndex": 8,
                            "props": {"text": "💡 Biz Taqdim Etayotgan Yechim", "fontSize": 28, "color": "#10B981", "bold": True},
                        },
                        {
                            "id": "card_right_desc",
                            "type": "text",
                            "x": 1000,
                            "y": 450,
                            "width": 760,
                            "height": 200,
                            "zIndex": 9,
                            "props": {"text": "1. 10 barobar tezkor raqamli platforma va avtomatlashtirish.\n2. Sun'iy intellekt orqali aniq moslashtirish.\n3. Xarajatlarni 40% ga qisqartirish modeli.", "fontSize": 20, "color": "#CBD5E1"},
                        },
                    ],
                }
            ],
        },
        {
            "title": "Bozor Hajmi va Imkoniyatlar (TAM, SAM, SOM)",
            "category": "Pitch Deck",
            "width": 1920,
            "height": 1080,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#0A0F1D", "#0284C7"]},
                    "elements": [
                        {
                            "id": "tam_title",
                            "type": "text",
                            "x": 120,
                            "y": 140,
                            "width": 1000,
                            "height": 80,
                            "zIndex": 1,
                            "props": {"text": "Bozor Sig'imi va Moliyaviy Potensial", "fontSize": 44, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "tam_c1",
                            "type": "shape",
                            "x": 120,
                            "y": 300,
                            "width": 520,
                            "height": 480,
                            "zIndex": 2,
                            "props": {"shapeType": "rounded_rectangle", "fillColor": "#1E293B", "cornerRadius": 16},
                        },
                        {
                            "id": "tam_val1",
                            "type": "text",
                            "x": 160,
                            "y": 360,
                            "width": 440,
                            "height": 80,
                            "zIndex": 3,
                            "props": {"text": "$12.4 B", "fontSize": 54, "color": "#38BDF8", "bold": True},
                        },
                        {
                            "id": "tam_sub1",
                            "type": "text",
                            "x": 160,
                            "y": 460,
                            "width": 440,
                            "height": 100,
                            "zIndex": 4,
                            "props": {"text": "TAM — Umumiy Global Bozor hajmi", "fontSize": 22, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "tam_c2",
                            "type": "shape",
                            "x": 700,
                            "y": 300,
                            "width": 520,
                            "height": 480,
                            "zIndex": 5,
                            "props": {"shapeType": "rounded_rectangle", "fillColor": "#1E293B", "cornerRadius": 16},
                        },
                        {
                            "id": "tam_val2",
                            "type": "text",
                            "x": 740,
                            "y": 360,
                            "width": 440,
                            "height": 80,
                            "zIndex": 6,
                            "props": {"text": "$3.2 B", "fontSize": 54, "color": "#00C4CC", "bold": True},
                        },
                        {
                            "id": "tam_sub2",
                            "type": "text",
                            "x": 740,
                            "y": 460,
                            "width": 440,
                            "height": 100,
                            "zIndex": 7,
                            "props": {"text": "SAM — Mintaqaviy xizmat ko'rsatish bozori", "fontSize": 22, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "tam_c3",
                            "type": "shape",
                            "x": 1280,
                            "y": 300,
                            "width": 520,
                            "height": 480,
                            "zIndex": 8,
                            "props": {"shapeType": "rounded_rectangle", "fillColor": "#1E293B", "cornerRadius": 16},
                        },
                        {
                            "id": "tam_val3",
                            "type": "text",
                            "x": 1320,
                            "y": 360,
                            "width": 440,
                            "height": 80,
                            "zIndex": 9,
                            "props": {"text": "$450 M", "fontSize": 54, "color": "#10B981", "bold": True},
                        },
                        {
                            "id": "tam_sub3",
                            "type": "text",
                            "x": 1320,
                            "y": 460,
                            "width": 440,
                            "height": 100,
                            "zIndex": 10,
                            "props": {"text": "SOM — Dastlabki 3 yilda egallanadigan ulush", "fontSize": 22, "color": "#FFFFFF", "bold": True},
                        },
                    ],
                }
            ],
        },
        {
            "title": "Biznes Model va Monetizatsiya",
            "category": "Pitch Deck",
            "width": 1920,
            "height": 1080,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#111827", "#1E1B4B"]},
                    "elements": [
                        {
                            "id": "bm_title",
                            "type": "text",
                            "x": 120,
                            "y": 140,
                            "width": 1000,
                            "height": 80,
                            "zIndex": 1,
                            "props": {"text": "Daromad Oqimlari (Business Model)", "fontSize": 44, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "bm_sub",
                            "type": "text",
                            "x": 120,
                            "y": 240,
                            "width": 1200,
                            "height": 60,
                            "zIndex": 2,
                            "props": {"text": "B2B obuna, tranzaksion komissiya va Enterprise xizmatlari", "fontSize": 22, "color": "#A5B4FC"},
                        },
                    ],
                }
            ],
        },
        {
            "title": "Startap Jamoasi va Rollar",
            "category": "Pitch Deck",
            "width": 1920,
            "height": 1080,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#022C22", "#064E3B"]},
                    "elements": [
                        {
                            "id": "tm_title",
                            "type": "text",
                            "x": 120,
                            "y": 140,
                            "width": 1000,
                            "height": 80,
                            "zIndex": 1,
                            "props": {"text": "Asosiy Jamoa va Tajriba", "fontSize": 44, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "tm_sub",
                            "type": "text",
                            "x": 120,
                            "y": 230,
                            "width": 1200,
                            "height": 60,
                            "zIndex": 2,
                            "props": {"text": "IT, Biznes va Marketing sohasida 7+ yillik tajribaga ega yetakchilar", "fontSize": 22, "color": "#6EE7B7"},
                        },
                    ],
                }
            ],
        },
        {
            "title": "Instagram Post: Startap Ishga Tushirildi!",
            "category": "Instagram Post",
            "width": 1080,
            "height": 1080,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#7D2AE8", "#00C4CC"]},
                    "elements": [
                        {
                            "id": "ig_box",
                            "type": "shape",
                            "x": 90,
                            "y": 90,
                            "width": 900,
                            "height": 900,
                            "zIndex": 1,
                            "props": {"shapeType": "rounded_rectangle", "fillColor": "#0F172A", "cornerRadius": 32},
                        },
                        {
                            "id": "ig_badge",
                            "type": "text",
                            "x": 160,
                            "y": 180,
                            "width": 600,
                            "height": 40,
                            "zIndex": 2,
                            "props": {"text": "🚀 KATTA YANGILIK", "fontSize": 22, "color": "#00C4CC", "bold": True},
                        },
                        {
                            "id": "ig_title",
                            "type": "text",
                            "x": 160,
                            "y": 260,
                            "width": 760,
                            "height": 220,
                            "zIndex": 3,
                            "props": {"text": "Biz Rasman Ishga Tushdik!", "fontSize": 56, "color": "#FFFFFF", "bold": True},
                        },
                        {
                            "id": "ig_desc",
                            "type": "text",
                            "x": 160,
                            "y": 520,
                            "width": 760,
                            "height": 200,
                            "zIndex": 4,
                            "props": {"text": "Endi startapingiz uchun mutaxassislarni topish va loyihangizni tahlil qilish yanada oson.", "fontSize": 26, "color": "#CBD5E1"},
                        },
                    ],
                }
            ],
        },
        {
            "title": "Instagram Post: Biz Jamoaga Mutaxassis Qidirmoqdamiz",
            "category": "Instagram Post",
            "width": 1080,
            "height": 1080,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#1E293B", "#0F172A"]},
                    "elements": [
                        {
                            "id": "hiring_title",
                            "type": "text",
                            "x": 120,
                            "y": 200,
                            "width": 840,
                            "height": 140,
                            "zIndex": 1,
                            "props": {"text": "WE ARE HIRING!", "fontSize": 64, "color": "#38BDF8", "bold": True},
                        },
                        {
                            "id": "hiring_sub",
                            "type": "text",
                            "x": 120,
                            "y": 380,
                            "width": 840,
                            "height": 80,
                            "zIndex": 2,
                            "props": {"text": "Bizning istiqbolli startap jamoamizga qo'shiling", "fontSize": 28, "color": "#FFFFFF"},
                        },
                    ],
                }
            ],
        },
        {
            "title": "Instagram Story: Yangi Funksionallik E'loni",
            "category": "Instagram Story",
            "width": 1080,
            "height": 1920,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#4F46E5", "#06B6D4"]},
                    "elements": [
                        {
                            "id": "st_title",
                            "type": "text",
                            "x": 100,
                            "y": 400,
                            "width": 880,
                            "height": 180,
                            "zIndex": 1,
                            "props": {"text": "Yangi Imkoniyatlar Taqdimoti", "fontSize": 54, "color": "#FFFFFF", "bold": True},
                        },
                    ],
                }
            ],
        },
        {
            "title": "YouTube Thumbnail: Startap Demo Day",
            "category": "YouTube Thumbnail",
            "width": 1280,
            "height": 720,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#B91C1C", "#1E1B4B"]},
                    "elements": [
                        {
                            "id": "yt_title",
                            "type": "text",
                            "x": 80,
                            "y": 160,
                            "width": 800,
                            "height": 180,
                            "zIndex": 1,
                            "props": {"text": "STARTAP PITCH\nDEMO DAY 2026", "fontSize": 60, "color": "#FBBF24", "bold": True},
                        },
                    ],
                }
            ],
        },
        {
            "title": "A4 Loyiha Pasporti va Reja",
            "category": "A4 Hujjat",
            "width": 1240,
            "height": 1754,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "color", "color": "#FFFFFF"},
                    "elements": [
                        {
                            "id": "a4_header",
                            "type": "text",
                            "x": 100,
                            "y": 120,
                            "width": 1040,
                            "height": 80,
                            "zIndex": 1,
                            "props": {"text": "STARTAP LOYIHA PASPORTI", "fontSize": 36, "color": "#0F172A", "bold": True},
                        },
                    ],
                }
            ],
        },
        {
            "title": "Startap Rivojlanish Yo'l Xaritasi (Roadmap)",
            "category": "Infografika",
            "width": 1920,
            "height": 1080,
            "pages": [
                {
                    "id": "page_1",
                    "background": {"type": "gradient", "gradient": ["#020617", "#0F172A"]},
                    "elements": [
                        {
                            "id": "rm_title",
                            "type": "text",
                            "x": 120,
                            "y": 140,
                            "width": 1000,
                            "height": 80,
                            "zIndex": 1,
                            "props": {"text": "Loyiha Bosqichlari va Roadmap", "fontSize": 44, "color": "#FFFFFF", "bold": True},
                        },
                    ],
                }
            ],
        },
    ]


# ============================================================================
# ENDPOINTLAR
# ============================================================================

@router.post("/designs", response_model=DesignResponse, summary="Yangi dizayn yaratish")
def create_design(
    request: CreateDesignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Yangi dizayn hujjati yaratadi. O'lchamlarni preset bo'yicha yoki custom px qabul qiladi.
    """
    w = request.width
    h = request.height

    if request.preset and request.preset in PRESETS:
        w, h = PRESETS[request.preset]

    doc_data = request.initial_document or get_default_blank_document(
        title=request.title,
        width=w,
        height=h,
        owner_id=current_user.id,
    )
    doc_data["width"] = w
    doc_data["height"] = h
    doc_data["title"] = request.title
    doc_data["ownerId"] = current_user.id

    new_design = Design(
        uuid=f"des_{uuid.uuid4().hex[:16]}",
        title=request.title,
        owner_id=current_user.id,
        width=w,
        height=h,
        document_data=doc_data,
        version=1,
        is_template=False,
    )
    db.add(new_design)
    db.commit()
    db.refresh(new_design)
    return new_design


@router.post("/ai-generate-presentation", response_model=AiPresentationResponse, summary="AI yordamida prezentatsiya dizaynini chizish")
def ai_generate_presentation(
    request: GenerateAiPresentationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    AI yordamida startap loyihasi ma'lumotlariga mos professional taqdimot dizaynini yaratadi:
    - 1920x1080 DevStudio kanvas formati (elementlar, shakllar, ranglar)
    - Mobil prezentatsiya ko'ruvchi uchun moslashtirilgan interaktiv slaydlar
    - Avtomatik tarzda shaxsiy dizayn sifatida ma'lumotlar bazasiga saqlaydi
    """
    generated = PresentationAIGenerator.generate(
        title=request.title or "Startap Loyihasi",
        category=request.category or "Ta'lim / IT",
        problem=request.problem,
        solution=request.solution,
        description=request.description,
        stage=request.stage or "G'oya",
        founder_name=request.founder_name or getattr(current_user, "full_name", "Loyiha Asoschisi"),
        founder_phone=request.founder_phone or getattr(current_user, "phone", "+998 90 123 45 67"),
        style=request.style or "cyber_navy",
        slides_count=request.slides_count or 10,
        owner_id=current_user.id,
    )

    doc_data = generated["document_data"]
    doc_title = generated["title"]

    new_design = Design(
        uuid=f"des_{uuid.uuid4().hex[:16]}",
        title=doc_title,
        owner_id=current_user.id,
        width=1920,
        height=1080,
        document_data=doc_data,
        version=1,
        is_template=False,
        template_category="Pitch Deck",
    )
    db.add(new_design)
    db.commit()
    db.refresh(new_design)

    return AiPresentationResponse(
        design_id=new_design.id,
        title=doc_title,
        style=generated["style"],
        slides_count=generated["slides_count"],
        document_data=doc_data,
        slides=generated["slides"],
    )


@router.get("/designs", response_model=List[DesignListItemResponse], summary="Foydalanuvchining dizaynlari ro'yxati")
def list_my_designs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Foydalanuvchining barcha shaxsiy dizaynlarini yuklash."""
    designs = db.query(Design).filter(
        Design.owner_id == current_user.id,
        Design.is_template == False,
    ).order_by(Design.updated_at.desc()).all()
    return designs


@router.get("/designs/{design_id}", response_model=DesignResponse, summary="Bitta dizayn hujjatini olish")
def get_design_by_id(
    design_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dizayn hujjati va uning barcha sahifalari/elementlari JSON sxemasini qaytaradi."""
    design = db.query(Design).filter(
        Design.id == design_id,
        Design.owner_id == current_user.id,
    ).first()
    if not design:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dizayn topilmadi yoki unga kirish huquqiga ega emassiz.",
        )
    return design


@router.put("/designs/{design_id}", response_model=DesignResponse, summary="Dizaynni saqlash / yangilash (Avtosaqlash)")
def update_design(
    design_id: int,
    request: UpdateDesignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Dizaynni yangilash (debounced autosave).
    Versiya raqamini oshiradi va yangi holatni bazada saqlaydi.
    """
    design = db.query(Design).filter(
        Design.id == design_id,
        Design.owner_id == current_user.id,
    ).first()
    if not design:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dizayn topilmadi.",
        )

    if request.title:
        design.title = request.title
    if request.thumbnail_url:
        design.thumbnail_url = request.thumbnail_url

    # Hujjat JSON ma'lumotlarini yangilash
    doc = request.document_data
    doc["updatedAt"] = datetime.utcnow().isoformat()
    design.version += 1
    doc["version"] = design.version

    design.document_data = doc
    if "width" in doc:
        design.width = doc["width"]
    if "height" in doc:
        design.height = doc["height"]

    design.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(design)
    return design


@router.delete("/designs/{design_id}", summary="Dizaynni o'chirish")
def delete_design(
    design_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dizaynni butunlay o'chirib tashlash."""
    design = db.query(Design).filter(
        Design.id == design_id,
        Design.owner_id == current_user.id,
    ).first()
    if not design:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dizayn topilmadi.",
        )
    db.delete(design)
    db.commit()
    return {"success": True, "message": "Dizayn muvaffaqiyatli o'chirildi."}


@router.post("/designs/{design_id}/duplicate", response_model=DesignResponse, summary="Dizayndan nusxa olish")
def duplicate_design(
    design_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mavjud dizaynni to'liq barcha sahifalari bilan dublikat (nusxa) qilish."""
    original = db.query(Design).filter(
        Design.id == design_id,
        Design.owner_id == current_user.id,
    ).first()
    if not original:
        raise HTTPException(status_code=404, detail="Asl dizayn topilmadi.")

    cloned_doc = dict(original.document_data)
    cloned_doc["id"] = f"des_{uuid.uuid4().hex[:12]}"
    cloned_doc["title"] = f"{original.title} (Nusxa)"
    cloned_doc["createdAt"] = datetime.utcnow().isoformat()
    cloned_doc["updatedAt"] = datetime.utcnow().isoformat()

    copy = Design(
        uuid=f"des_{uuid.uuid4().hex[:16]}",
        title=f"{original.title} (Nusxa)",
        owner_id=current_user.id,
        width=original.width,
        height=original.height,
        document_data=cloned_doc,
        thumbnail_url=original.thumbnail_url,
        version=1,
        is_template=False,
    )
    db.add(copy)
    db.commit()
    db.refresh(copy)
    return copy


@router.get("/templates", summary="Tayyor shablonlar ro'yxati")
def list_templates():
    """
    Dizayn yaratish uchun 10+ rasmiy startap shablonlari.
    """
    templates = get_built_in_templates()
    return [
        {
            "id": idx + 1,
            "title": t["title"],
            "category": t["category"],
            "width": t["width"],
            "height": t["height"],
            "pageCount": len(t["pages"]),
        }
        for idx, t in enumerate(templates)
    ]


@router.post("/templates/{template_id}/use", response_model=DesignResponse, summary="Shablondan foydalanib yangi dizayn yaratish")
def use_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Tanlangan shablonni foydalanuvchining shaxsiy dizaynlariga qo'shib, tahrirlashga tayyor qiladi."""
    templates = get_built_in_templates()
    if template_id < 1 or template_id > len(templates):
        raise HTTPException(status_code=404, detail="Shablon topilmadi.")

    selected = templates[template_id - 1]
    doc = {
        "id": f"des_{uuid.uuid4().hex[:12]}",
        "title": selected["title"],
        "ownerId": current_user.id,
        "width": selected["width"],
        "height": selected["height"],
        "pages": selected["pages"],
        "createdAt": datetime.utcnow().isoformat(),
        "updatedAt": datetime.utcnow().isoformat(),
        "version": 1,
    }

    new_design = Design(
        uuid=f"des_{uuid.uuid4().hex[:16]}",
        title=selected["title"],
        owner_id=current_user.id,
        width=selected["width"],
        height=selected["height"],
        document_data=doc,
        version=1,
        is_template=False,
    )
    db.add(new_design)
    db.commit()
    db.refresh(new_design)
    return new_design


@router.post("/uploads", summary="Muharrir uchun rasm yuklash")
async def upload_asset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Dizaynga qo'shish uchun rasm yuklash.
    Hajm va turini tekshiradi, statik papkaga saqlab havolasini qaytaradi.
    """
    allowed_types = ["image/jpeg", "image/png", "image/webp", "image/svg+xml"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Faqat JPG, PNG, WEBP yoki SVG rasmlar qabul qilinadi.",
        )

    ext = Path(file.filename or "image.png").suffix or ".png"
    safe_name = f"asset_{current_user.id}_{uuid.uuid4().hex[:12]}{ext}"
    dest_path = UPLOADS_DIR / safe_name

    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = dest_path.stat().st_size
    file_url = f"/uploads/{safe_name}"

    asset = DesignAsset(
        owner_id=current_user.id,
        file_url=file_url,
        file_name=file.filename or safe_name,
        file_size=file_size,
        mime_type=file.content_type or "image/png",
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)

    return {
        "success": True,
        "asset_id": asset.id,
        "file_url": file_url,
        "file_name": asset.file_name,
    }


@router.post("/designs/{design_id}/export", summary="Server-side dizaynni eksport qilish (PDF / PNG / JPG)")
def export_design(
    design_id: int,
    request: ExportDesignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Pillow vositasida serverda to'liq dizaynni chizib,
    PDF, PNG yoki JPG formatida yuklab olish havolasini tayyorlaydi.
    """
    design = db.query(Design).filter(
        Design.id == design_id,
        Design.owner_id == current_user.id,
    ).first()
    if not design:
        raise HTTPException(status_code=404, detail="Dizayn topilmadi.")

    file_url = export_design_document(
        design_id=design.id,
        document_data=design.document_data,
        export_format=request.format,
        page_index=request.page_index,
        all_pages=request.all_pages,
    )

    return {
        "success": True,
        "format": request.format,
        "file_url": file_url,
        "download_url": file_url,
    }
