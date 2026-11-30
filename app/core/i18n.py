from typing import Optional
from fastapi import Request, Query


SUPPORTED_LANGUAGES = ["uz", "uz_cyrl", "ru", "en"]
DEFAULT_LANGUAGE = "uz"


def normalize_lang_code(raw: Optional[str]) -> str:
    """Til kodini standart formatga keltiradi: uz, uz_cyrl, ru, en."""
    if not raw:
        return DEFAULT_LANGUAGE

    clean = raw.strip().lower().replace("-", "_")

    if clean in ("uz_cyrl", "uz_cyr", "uz_kirill", "uzk"):
        return "uz_cyrl"
    if clean.startswith("uz"):
        return "uz"
    if clean.startswith("ru"):
        return "ru"
    if clean.startswith("en"):
        return "en"

    return DEFAULT_LANGUAGE


def get_request_language(
    request: Request,
    lang: Optional[str] = Query(None, description="Tanlangan til (uz, uz_cyrl, ru, en)")
) -> str:
    """So'rovdan tilni aniqlash dependency'si:
    1. Query parametri: ?lang=ru
    2. Header: Accept-Language: ru yoki uz_cyrl
    3. Standart: uz
    """
    if lang:
        return normalize_lang_code(lang)

    accept_lang = request.headers.get("Accept-Language")
    if accept_lang:
        # Masalan: "ru-RU,ru;q=0.9,en-US;q=0.8,uz;q=0.7"
        parts = accept_lang.split(",")
        if parts:
            first = parts[0].split(";")[0].strip()
            return normalize_lang_code(first)

    return DEFAULT_LANGUAGE
