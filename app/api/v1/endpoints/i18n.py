import logging
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.language import Language
from app.models.translation import Translation
from app.services.translation_service import (
    sync_entity_translations,
    get_all_translations_for_entity,
    translate_text
)
from app.core.i18n import get_request_language, SUPPORTED_LANGUAGES

logger = logging.getLogger("i18n-api")

router = APIRouter(prefix="/i18n", tags=["Ko'p tillilik va Tarjimalar (i18n & Translations)"])


class LanguageResponse(BaseModel):
    code: str
    name: str
    native_name: str
    is_active: bool
    is_default: bool
    sort_order: int


class LanguageUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None
    sort_order: Optional[int] = None


class TranslationFieldItem(BaseModel):
    lang: str
    value: str
    is_verified: bool = False


class TranslationUpdateRequest(BaseModel):
    entity_type: str
    entity_id: str
    field: str
    translations: Dict[str, str]  # {"uz": "...", "uz_cyrl": "...", "ru": "...", "en": "..."}
    mark_verified: bool = True


class RetranslateRequest(BaseModel):
    entity_type: str
    entity_id: str
    field: Optional[str] = None
    source_lang: str = "uz"


class TextTranslateRequest(BaseModel):
    text: str
    source_lang: str = "uz"
    target_lang: str = "en"


@router.get("/languages", response_model=List[LanguageResponse], summary="Platformada qo'llab-quvvatlanadigan barcha tillar")
def list_languages(db: Session = Depends(get_db)):
    langs = db.query(Language).order_by(Language.sort_order.asc()).all()
    if not langs:
        # Default tillarni yaratish
        default_langs = [
            Language(code="uz", name="O'zbekcha", native_name="O'zbekcha", is_active=True, is_default=True, sort_order=1),
            Language(code="uz_cyrl", name="O'zbekcha (kirill)", native_name="Ўзбекча", is_active=True, is_default=False, sort_order=2),
            Language(code="ru", name="Ruscha", native_name="Русский", is_active=True, is_default=False, sort_order=3),
            Language(code="en", name="Inglizcha", native_name="English", is_active=True, is_default=False, sort_order=4),
        ]
        db.add_all(default_langs)
        db.commit()
        langs = default_langs

    return [
        LanguageResponse(
            code=l.code,
            name=l.name,
            native_name=l.native_name,
            is_active=l.is_active,
            is_default=l.is_default,
            sort_order=l.sort_order
        ) for l in langs
    ]


@router.put("/admin/languages/{code}", summary="Til holatini o'zgartirish (yoqish/o'chirish/default)")
def update_language(code: str, req: LanguageUpdateRequest, db: Session = Depends(get_db)):
    lang = db.query(Language).filter(Language.code == code).first()
    if not lang:
        raise HTTPException(status_code=404, detail="Til topilmadi")

    if req.is_active is not None:
        lang.is_active = req.is_active
    if req.sort_order is not None:
        lang.sort_order = req.sort_order
    if req.is_default is not None and req.is_default:
        db.query(Language).update({"is_default": False})
        lang.is_default = True

    db.commit()
    return {"message": "Til sozlamalari yangilandi", "code": code}


@router.get("/admin/translations/{entity_type}/{entity_id}", summary="Muayyan entity ning barcha tillardagi tarjimalarini olish")
def get_entity_translations(entity_type: str, entity_id: str, db: Session = Depends(get_db)):
    return get_all_translations_for_entity(db, entity_type, entity_id)


@router.put("/admin/translations", summary="Admin tomonidan tarjimalarni qo'lda saqlash va tasdiqlash")
def save_entity_translations(req: TranslationUpdateRequest, db: Session = Depends(get_db)):
    for lang, val in req.translations.items():
        if not val:
            continue
        t = db.query(Translation).filter(
            Translation.entity_type == req.entity_type,
            Translation.entity_id == req.entity_id,
            Translation.field == req.field,
            Translation.lang == lang
        ).first()

        if not t:
            t = Translation(
                entity_type=req.entity_type,
                entity_id=req.entity_id,
                field=req.field,
                lang=lang,
                value=val,
                is_auto=False,
                is_verified=req.mark_verified
            )
            db.add(t)
        else:
            t.value = val
            t.is_auto = False
            t.is_verified = req.mark_verified

    db.commit()
    return {"message": "Tarjimalar muvaffaqiyatli saqlandi va tasdiqlandi"}


@router.post("/admin/translations/retranslate", summary="Muayyan obyekt yoki maydonni qayta tarjima qilish")
def retranslate_entity(
    req: RetranslateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Asl matnni olish
    src_record = db.query(Translation).filter(
        Translation.entity_type == req.entity_type,
        Translation.entity_id == req.entity_id,
        Translation.lang == req.source_lang
    ).first()

    if not src_record:
        raise HTTPException(status_code=404, detail="Asl manba matni topilmadi")

    def run_retranslation():
        local_db = Session(bind=db.get_bind())
        try:
            sync_entity_translations(
                local_db,
                entity_type=req.entity_type,
                entity_id=req.entity_id,
                field=src_record.field,
                source_lang=req.source_lang,
                text=src_record.value,
                force_retranslate=True
            )
        finally:
            local_db.close()

    background_tasks.add_task(run_retranslation)
    return {"message": "Qayta tarjima qilish fon vazifasiga qo'shildi"}


@router.post("/translate-text", summary="Ixtiyoriy matnni tarjima qilish (NLLB / Transliteratsiya)")
def translate_single_text(req: TextTranslateRequest):
    result = translate_text(req.text, req.source_lang, req.target_lang)
    return {
        "original_text": req.text,
        "source_lang": req.source_lang,
        "target_lang": req.target_lang,
        "translated_text": result
    }
