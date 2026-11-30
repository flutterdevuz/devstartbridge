import os
import logging
from typing import Optional, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("nllb-translator")

app = FastAPI(
    title="NLLB-200 Translation Microservice",
    description="Meta NLLB-200 (facebook/nllb-200-distilled-600M) asosida ishlovchi bepul, kalitsiz tarjima mikroservisi.",
    version="1.0.0"
)

# NLLB-200 til kodlari
# uz -> uzn_Latn, ru -> rus_Cyrl, en -> eng_Latn
LANG_MAP = {
    "uz": "uzn_Latn",
    "uz_cyrl": "uzn_Cyrl",
    "ru": "rus_Cyrl",
    "en": "eng_Latn"
}

MODEL_NAME = os.environ.get("NLLB_MODEL_NAME", "facebook/nllb-200-distilled-600M")

tokenizer = None
model = None
is_model_loaded = False


def load_nllb_model():
    global tokenizer, model, is_model_loaded
    if is_model_loaded:
        return
    try:
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        import torch

        logger.info(f"NLLB-200 modeli yuklanmoqda ({MODEL_NAME})...")
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME).to(device)
        is_model_loaded = True
        logger.info(f"NLLB-200 modeli muvaffaqiyatli yuklandi (device: {device}).")
    except Exception as e:
        logger.error(f"NLLB modelini yuklashda xatolik: {e}")
        is_model_loaded = False


class TranslationRequest(BaseModel):
    text: str
    source_lang: str = "uz"
    target_lang: str = "en"


class TranslationResponse(BaseModel):
    source_lang: str
    target_lang: str
    original_text: str
    translated_text: str
    model: str = "facebook/nllb-200-distilled-600M"


class BatchTranslationRequest(BaseModel):
    texts: List[str]
    source_lang: str = "uz"
    target_lang: str = "en"


class BatchTranslationResponse(BaseModel):
    source_lang: str
    target_lang: str
    translations: List[str]


@app.on_event("startup")
async def startup_event():
    # Modelni fonda yuklash
    try:
        load_nllb_model()
    except Exception as e:
        logger.warning(f"Dastlabki yuklash kutilmoqda: {e}")


@app.get("/health")
def health_check():
    return {
        "status": "online",
        "model_loaded": is_model_loaded,
        "model_name": MODEL_NAME,
        "supported_languages": list(LANG_MAP.keys())
    }


@app.post("/translate", response_model=TranslationResponse)
def translate(req: TranslationRequest):
    if not req.text or not req.text.strip():
        return TranslationResponse(
            source_lang=req.source_lang,
            target_lang=req.target_lang,
            original_text=req.text,
            translated_text=req.text
        )

    src_code = LANG_MAP.get(req.source_lang.lower())
    tgt_code = LANG_MAP.get(req.target_lang.lower())

    if not src_code or not tgt_code:
        raise HTTPException(status_code=400, detail=f"Noma'lum til kodi: {req.source_lang} -> {req.target_lang}")

    if req.source_lang == req.target_lang:
        return TranslationResponse(
            source_lang=req.source_lang,
            target_lang=req.target_lang,
            original_text=req.text,
            translated_text=req.text
        )

    global is_model_loaded, tokenizer, model
    if not is_model_loaded:
        load_nllb_model()

    if not is_model_loaded:
        raise HTTPException(
            status_code=503,
            detail="NLLB-200 modeli hozircha xotiraga yuklanmagan. Transformers/Torch kutubxonalari mavjudligini tekshiring."
        )

    try:
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        tokenizer.src_lang = src_code
        inputs = tokenizer(req.text, return_tensors="pt").to(device)
        forced_bos_token_id = tokenizer.lang_code_to_id[tgt_code]

        generated_tokens = model.generate(
            **inputs,
            forced_bos_token_id=forced_bos_token_id,
            max_length=512
        )
        result = tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)[0]

        return TranslationResponse(
            source_lang=req.source_lang,
            target_lang=req.target_lang,
            original_text=req.text,
            translated_text=result
        )
    except Exception as e:
        logger.error(f"Tarjima bajarishda xatolik: {e}")
        raise HTTPException(status_code=500, detail=f"Tarjima xatoligi: {str(e)}")


@app.post("/batch-translate", response_model=BatchTranslationResponse)
def batch_translate(req: BatchTranslationRequest):
    if not req.texts:
        return BatchTranslationResponse(
            source_lang=req.source_lang,
            target_lang=req.target_lang,
            translations=[]
        )

    src_code = LANG_MAP.get(req.source_lang.lower())
    tgt_code = LANG_MAP.get(req.target_lang.lower())

    if not src_code or not tgt_code:
        raise HTTPException(status_code=400, detail=f"Noma'lum til kodi: {req.source_lang} -> {req.target_lang}")

    global is_model_loaded
    if not is_model_loaded:
        load_nllb_model()

    if not is_model_loaded:
        raise HTTPException(status_code=503, detail="NLLB modeli yuklanmagan")

    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer.src_lang = src_code
    inputs = tokenizer(req.texts, return_tensors="pt", padding=True, truncation=True, max_length=512).to(device)
    forced_bos_token_id = tokenizer.lang_code_to_id[tgt_code]

    generated_tokens = model.generate(
        **inputs,
        forced_bos_token_id=forced_bos_token_id,
        max_length=512
    )
    results = tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)

    return BatchTranslationResponse(
        source_lang=req.source_lang,
        target_lang=req.target_lang,
        translations=results
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=False)
