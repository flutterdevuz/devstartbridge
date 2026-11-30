import os
import json
import logging
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import urllib.parse
import urllib.request
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.translation import Translation
from app.models.language import Language
from app.services.transliteration_service import latin_to_cyrillic, cyrillic_to_latin

logger = logging.getLogger("translation-service")

TRANSLATION_SERVICE_URL = os.environ.get("TRANSLATION_SERVICE_URL", "http://127.0.0.1:8001")


class TranslationProvider(ABC):
    """Tarjima provayderlari uchun abstrakt interfeys.
    Kelajakda NLLB, MyMemory, Google Translate yoki DeepL provayderlarini
    bir xil interfeys orqali almashtirish imkonini beradi.
    """

    @abstractmethod
    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Berilgan matnni source_lang tilidan target_lang tiliga o'giradi."""
        pass


class NLLBProvider(TranslationProvider):
    """Meta NLLB-200 mikroservisi orqali kalitsiz, bepul tarjima qiluvchi bosh provayder."""

    def __init__(self, service_url: str = TRANSLATION_SERVICE_URL, timeout: float = 8.0):
        self.service_url = service_url.rstrip("/")
        self.timeout = timeout

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        if not text or not text.strip():
            return text or ""

        url = f"{self.service_url}/translate"
        payload = json.dumps({
            "text": text,
            "source_lang": source_lang,
            "target_lang": target_lang
        }).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("translated_text", text)


class MyMemoryProvider(TranslationProvider):
    """Zaxira kalitsiz bepul tarjima provayderi (MyMemory Free API).
    NLLB mikroservisi o'chiq bo'lsa yoki javob bermasa ishlatiladi.
    """

    def __init__(self, timeout: float = 6.0):
        self.timeout = timeout

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        if not text or not text.strip():
            return text or ""

        # Til kodlarini moslash: uz, ru, en
        src = "uz" if source_lang in ("uz", "uz_cyrl") else source_lang
        tgt = "uz" if target_lang in ("uz", "uz_cyrl") else target_lang

        if src == tgt:
            return text

        # Matn 500 belgidan oshsa, qismlarga bo'lib tarjima qilish
        if len(text) > 480:
            chunks = [text[i:i + 450] for i in range(0, len(text), 450)]
            translated_chunks = [self.translate(chunk, src, tgt) for chunk in chunks]
            return "".join(translated_chunks)

        q = urllib.parse.quote(text)
        url = f"https://api.mymemory.translated.net/get?q={q}&langpair={src}|{tgt}"
        req = urllib.request.Request(url, headers={"User-Agent": "DevStartBridge-i18n/1.0"})

        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            res_text = data.get("responseData", {}).get("translatedText")
            if res_text and not res_text.startswith("MYMEMORY WARNING"):
                return res_text
            raise RuntimeError(f"MyMemory javob xatoligi: {data}")


class CompositeTranslationProvider(TranslationProvider):
    """Birlashgan provayder: NLLB -> MyMemory (fallback) -> xatolikda asl matn."""

    def __init__(self):
        self.nllb = NLLBProvider()
        self.mymemory = MyMemoryProvider()

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        if not text or not text.strip():
            return text or ""

        # 1. NLLB orqali sinab ko'rish
        try:
            return self.nllb.translate(text, source_lang, target_lang)
        except Exception as e_nllb:
            logger.warning(f"NLLB mikroservisiga ulanishda xatolik ({e_nllb}). MyMemory fallback ishlatilmoqda...")

        # 2. MyMemory orqali sinab ko'rish
        try:
            return self.mymemory.translate(text, source_lang, target_lang)
        except Exception as e_mm:
            logger.error(f"MyMemory tarjima provayderida ham xatolik: {e_mm}")

        # 3. Agar ikkisi ham ishlamasa, asl matnni qaytarish (keyinroq navbatda qayta urunadi)
        return text


# Global default provider
default_provider = CompositeTranslationProvider()


class TranslationService:
    @staticmethod
    def translate_text(text: str, target_lang: str, source_lang: str = "uz") -> str:
        return translate_text(text, source_lang=source_lang, target_lang=target_lang)


translation_service = TranslationService()


def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    """Yagona tarjima funksiyasi:
    - uz <-> uz_cyrl: qoidaga asoslangan transliteratsiya (model ishlatilmaydi)
    - uz <-> ru, uz <-> en: NLLB / MyMemory orqali tarjima
    - uz_cyrl -> ru/en: avval uz (lotin) ga transliteratsiya qilinadi, keyin tarjima qilinadi.
    """
    if not text or not text.strip():
        return text or ""

    source_lang = source_lang.lower()
    target_lang = target_lang.lower()

    if source_lang == target_lang:
        return text

    # 1. Lotin <-> Kirill transliteratsiyasi (Model talab qilinmaydi, 100% ichki)
    if source_lang == "uz" and target_lang == "uz_cyrl":
        return latin_to_cyrillic(text)
    if source_lang == "uz_cyrl" and target_lang == "uz":
        return cyrillic_to_latin(text)

    # 2. Agar manba uz_cyrl bo'lsa, avval uz ga keltiramiz
    norm_text = text
    norm_src = source_lang
    if source_lang == "uz_cyrl":
        norm_text = cyrillic_to_latin(text)
        norm_src = "uz"

    # 3. Agar maqsad uz_cyrl bo'lsa (masalan ru -> uz_cyrl yoki en -> uz_cyrl)
    if target_lang == "uz_cyrl":
        uz_translated = default_provider.translate(norm_text, norm_src, "uz")
        return latin_to_cyrillic(uz_translated)

    # 4. Standart tarjima (uz -> ru, uz -> en, ru -> uz, en -> uz, ru <-> en)
    return default_provider.translate(norm_text, norm_src, target_lang)


def sync_entity_translations(
    db: Session,
    entity_type: str,
    entity_id: Any,
    field: str,
    source_lang: str,
    text: str,
    force_retranslate: bool = False
) -> Dict[str, str]:
    """Berilgan entity va maydon uchun 4 ta tilda tarjimalarni sinxronlaydi:
    uz, uz_cyrl, ru, en.
    Agar tarjima mavjud bo'lsa va is_verified=True bo'lsa, ustidan yozilmaydi.
    """
    if not text:
        return {}

    str_id = str(entity_id)
    source_lang = source_lang.lower()
    supported_langs = ["uz", "uz_cyrl", "ru", "en"]

    # 1. Manba tilidagi yozuvni saqlash (yoki yangilash)
    existing_src = db.query(Translation).filter(
        Translation.entity_type == entity_type,
        Translation.entity_id == str_id,
        Translation.field == field,
        Translation.lang == source_lang
    ).first()

    if not existing_src:
        existing_src = Translation(
            entity_type=entity_type,
            entity_id=str_id,
            field=field,
            lang=source_lang,
            value=text,
            is_auto=False,
            is_verified=True
        )
        db.add(existing_src)
    else:
        existing_src.value = text
        existing_src.updated_at = datetime.utcnow()

    db.commit()

    results = {source_lang: text}

    # 2. Qolgan 3 ta tilni tarjima qilish
    for tgt_lang in supported_langs:
        if tgt_lang == source_lang:
            continue

        existing_trans = db.query(Translation).filter(
            Translation.entity_type == entity_type,
            Translation.entity_id == str_id,
            Translation.field == field,
            Translation.lang == tgt_lang
        ).first()

        # Agar admin qo'lda tahrirlagan bo'lsa (is_verified=True) va force emas bo'lsa, tegilmaydi
        if existing_trans and existing_trans.is_verified and not force_retranslate:
            results[tgt_lang] = existing_trans.value
            continue

        try:
            translated_val = translate_text(text, source_lang, tgt_lang)
            if not existing_trans:
                new_trans = Translation(
                    entity_type=entity_type,
                    entity_id=str_id,
                    field=field,
                    lang=tgt_lang,
                    value=translated_val,
                    is_auto=True,
                    is_verified=False
                )
                db.add(new_trans)
            else:
                existing_trans.value = translated_val
                existing_trans.is_auto = True
                existing_trans.updated_at = datetime.utcnow()
            db.commit()
            results[tgt_lang] = translated_val
        except Exception as e:
            logger.error(f"Xatolik: {entity_type}:{str_id}:{field} ({source_lang}->{tgt_lang}): {e}")
            # Xatolik bo'lsa fallback qilib transliteratsiya yoki asl matnni qo'yish
            fallback_val = latin_to_cyrillic(text) if tgt_lang == "uz_cyrl" else text
            results[tgt_lang] = fallback_val

    return results


def get_entity_translation(
    db: Session,
    entity_type: str,
    entity_id: Any,
    field: str,
    target_lang: str,
    default_value: Optional[str] = None
) -> str:
    """Muayyan maydonning so'ralgan tildagi tarjimasini qaytaradi.
    Fallback zanjiri: target_lang -> uz -> en -> default_value.
    """
    str_id = str(entity_id)
    target_lang = target_lang.lower()

    # 1. So'ralgan til
    t = db.query(Translation).filter(
        Translation.entity_type == entity_type,
        Translation.entity_id == str_id,
        Translation.field == field,
        Translation.lang == target_lang
    ).first()
    if t and t.value:
        return t.value

    # 2. Agar uz_cyrl bo'lsa, uz dan transliteratsiya qilish
    if target_lang == "uz_cyrl":
        uz_t = db.query(Translation).filter(
            Translation.entity_type == entity_type,
            Translation.entity_id == str_id,
            Translation.field == field,
            Translation.lang == "uz"
        ).first()
        if uz_t and uz_t.value:
            return latin_to_cyrillic(uz_t.value)

    # 3. Fallback uz (boshlang'ich default)
    if target_lang != "uz":
        uz_t = db.query(Translation).filter(
            Translation.entity_type == entity_type,
            Translation.entity_id == str_id,
            Translation.field == field,
            Translation.lang == "uz"
        ).first()
        if uz_t and uz_t.value:
            return uz_t.value

    # 4. Fallback en
    if target_lang != "en":
        en_t = db.query(Translation).filter(
            Translation.entity_type == entity_type,
            Translation.entity_id == str_id,
            Translation.field == field,
            Translation.lang == "en"
        ).first()
        if en_t and en_t.value:
            return en_t.value

    return default_value or ""


def get_all_translations_for_entity(
    db: Session,
    entity_type: str,
    entity_id: Any
) -> Dict[str, Dict[str, Any]]:
    """Admin panel uchun entity ning barcha maydonlari va tillardagi tarjimalarini qaytaradi.
    Format:
    {
        "field_name": {
            "uz": {"value": "...", "is_auto": False, "is_verified": True},
            "uz_cyrl": {"value": "...", "is_auto": True, "is_verified": False},
            "ru": {"value": "...", "is_auto": True, "is_verified": False},
            "en": {"value": "...", "is_auto": True, "is_verified": False}
        }
    }
    """
    str_id = str(entity_id)
    records = db.query(Translation).filter(
        Translation.entity_type == entity_type,
        Translation.entity_id == str_id
    ).all()

    res: Dict[str, Dict[str, Any]] = {}
    for r in records:
        if r.field not in res:
            res[r.field] = {}
        res[r.field][r.lang] = {
            "value": r.value,
            "is_auto": r.is_auto,
            "is_verified": r.is_verified,
            "updated_at": r.updated_at.isoformat() if r.updated_at else None
        }
    return res
