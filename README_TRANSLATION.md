# DevStartBridge — Ko'p tillilik (i18n) va Avtomatik Tarjima Tizimi

Ushbu loyihada hech qanday pullik API kalitsiz (OpenAI/Google Cloud kalitisiz) to'liq avtonom ishlovchi 4 tilli lokalizatsiya tizimi joriy etilgan.

---

## 1. Qo'llab-quvvatlanadigan Tillar (4 ta)
1. **`uz`** — O'zbekcha (lotin alifbosida) — Asosiy standart til (Default)
2. **`uz_cyrl`** — Ўзбекча (кирилл алифбосида) — Qoidaga asoslangan ikki tomonlama transliteratsiya
3. **`ru`** — Русский — Rus tili
4. **`en`** — English — Ingliz tili

> **Fallback tartibi:** Tanlangan til → `uz` (lotin) → `en` (inglizcha).

---

## 2. Server uchun Minimal Talablar (Hardware Requirements)
* **CPU:** 2 yadroli yoki undan yuqori (x86_64 yoki ARM64)
* **RAM (Xotira):**
  * NLLB-200 (600M distilled) CPU rejimida: **kamida 2.5 GB - 3 GB bo'sh operativ xotira (RAM)**
  * Agar GPU (NVIDIA CUDA) bo'lsa: **kamida 1.5 GB VRAM**
* **Disk hajmi:** ~1.5 GB (model og'irliklari va kesh uchun)

---

## 3. Tarjima Arxitekturasi
1. **Meta NLLB-200 (Birlamchi provayder):**
   * Model: `facebook/nllb-200-distilled-600M` (Hugging Face ochiq litsenziyasi, bepul, kalitsiz).
   * Alifbo xaritalari: `uz` → `uzn_Latn`, `ru` → `rus_Cyrl`, `en` → `eng_Latn`.
   * Model birinchi startda avtomatik yuklanadi va Docker hajmi (volume)da keshlanadi.
2. **MyMemory Free API (Zaxira / Fallback provayder):**
   * Agar NLLB mikroservisi o'chiq bo'lsa yoki serverda RAM yetishmasa, tizim avtomatik tarzda kalitsiz ishlovchi MyMemory servisiga ulanadi.
3. **Ichki Transliteratsiya (`uz` ↔ `uz_cyrl`):**
   * Lotin va Kirill alifbolari o'rtasida og'ir neyron model ishlatilmaydi.
   * `app/services/transliteration_service.py` qoidaga asoslangan 100% aniqlikdagi modul orqali `sh, ch, o', g', yo, yu, ya, ye` va so'z boshidagi `e/э` qoidalarini bir zumda (0.001 soniyada) transliteratsiya qiladi.

---

## 4. Ishga tushirish Buyruqlari

### A) Docker Compose orqali (Tavsiya etiladi)
Ikkala servis (Backend + NLLB Translator) bitta buyruq bilan birga ishga tushadi:
```bash
docker-compose up -d --build
```
Loglarni kuzatish:
```bash
docker-compose logs -f translator
```

### B) Lokal Python orqali (Alohida mikroservis)
1. Translator papkasiga kiring va kutubxonalarni o'rnating:
```bash
cd translator
pip install -r requirements.txt
python main.py
```
Translator `http://127.0.0.1:8001` portida ishga tushadi.

2. Backendni ishga tushiring:
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir app --reload-dir web
```

---

## 5. API dan Foydalanish
So'rovlarda tilni berishning 2 xil usuli mavjud:
1. **Query parametri:** `GET /api/v1/system/faqs?lang=ru`
2. **HTTP Header:** `Accept-Language: uz_cyrl` yoki `Accept-Language: en`

Admin API'lar:
* `GET /api/v1/i18n/languages` — Tillar ro'yxati va holati
* `PUT /api/v1/i18n/admin/languages/{code}` — Tilni yoqish/o'chirish
* `GET /api/v1/i18n/admin/translations/{entity_type}/{entity_id}` — Barcha 4 tildagi tarjimalar
* `PUT /api/v1/i18n/admin/translations` — Qo'lda tahrirlash va tasdiqlash (`is_verified=True`)
* `POST /api/v1/i18n/admin/translations/retranslate` — Qayta tarjima qilish
