import os
from contextlib import asynccontextmanager
import logging
import re
from typing import Optional
from fastapi import FastAPI, Request, Depends, HTTPException, status, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, RedirectResponse, HTMLResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from fastapi.openapi.utils import get_openapi
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.config import settings
from app.database import Base, engine, SessionLocal, active_db_type, get_db
from app.models.user import User, SpecialistProfile
from app.services.security import verify_password, decode_access_token
from app.api.v1.api import api_router
from seed_data import seed_database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("devstartbridge")

openapi_tags = [
    {
        "name": "Autentifikatsiya (Email & Telefon)",
        "description": "Email/Parol va Telefon raqami orqali 4 xonali SMS OTP (+998 91 234 57 89 -> 5555) kirish tizimi.",
    },
    {
        "name": "Onboarding (Startap & Mutaxassis)",
        "description": "Rol tanlash (Startup egasiman / Jamoa qidiryapman), Step 1/3, Step 2/3 va Step 3/3 AI tahlil oqimlari.",
    },
    {
        "name": "Startaplar va Boshqaruv (Projects & Startuper)",
        "description": "Startuper Asosiy (Home) ekrani, Loyiha holati (G'oya, MVP, Prototip), Jamoa tarkibi va Rol-xarita boshqaruvi (+ Qo'shish / - Olib tashlash).",
    },
    {
        "name": "Startap Vakansiyalari (Candidate & Vacancies)",
        "description": "Nomzodlar uchun vakansiyalar qidiruv lentasi (EduPay, FinTravel), filtrlash, vakansiya sahifasi va 'Ariza yuborish' CTA.",
    },
    {
        "name": "Mutaxassislar va Nomzodlar (Startuper & Candidates)",
        "description": "Startap asoschisi uchun nomzodlar qidiruvi, filtrlash (UX dizayner, Mobil dasturchi, Frontend, Backend), Sardor Ergashev kandidat sahifasi, CV yuklab olish va 'Murojaat qilish'.",
    },
    {
        "name": "Saqlanganlar (Bookmarks)",
        "description": "Qiziqtirgan nomzodlar va startap vakansiyalarini saqlab qo'yish (Bookmark ribbon toggle).",
    },
    {
        "name": "Sun'iy Intellekt va Tavsiyalar (AI Engine)",
        "description": "✨ AI matnini kiritish generatori, 4 mezonli 10 ballik tahlil (8/10, 8/10, 3/10, 7/10), 'Qo'shimcha o'rganish uchun kuchli ko'nikmalar' banneri.",
    },
    {
        "name": "Takliflar va Matchmaking (Invitations)",
        "description": "Bir tugma bilan butun jamoaga 'TEZ TAKLIF' (Quick Invite), taklif va arizalarni qabul qilish / rad etish.",
    },
    {
        "name": "Tizim, Statistika va FAQ (System & Platform)",
        "description": "Platforma statistikasi, Ticker rollari, Ilovani yuklab olish havolalari, Aloqa kontaktlari, Maxfiylik siyosati va 6 ta FAQ savollari.",
    },
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("DevStartBridge yagona backend tizimi ishga tushmoqda...")
    try:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        seed_database(db)
        db.close()
        logger.info(f"Ma'lumotlar bazasi ({active_db_type}) muvaffaqiyatli tayyorlandi.")
        # Telegram Support Bot Polling fon xizmatini ishga tushirish
        try:
            from app.services.telegram_bot import TelegramBotService
            TelegramBotService.start_polling()
        except Exception as te:
            logger.warning(f"Telegram Support Bot polling xizmatini boshlashda xatolik: {te}")
        # Telegram Payment Bot Polling fon xizmatini ishga tushirish
        try:
            from app.services.telegram_payment_bot import TelegramPaymentBotService
            TelegramPaymentBotService.start_polling()
        except Exception as pe:
            logger.warning(f"Telegram Payment Bot polling xizmatini boshlashda xatolik: {pe}")
    except Exception as e:
        logger.error(f"Dastlabki sozlashda xatolik: {e}")
    yield
    try:
        from app.services.telegram_bot import TelegramBotService
        TelegramBotService.stop_polling()
    except Exception:
        pass
    try:
        from app.services.telegram_payment_bot import TelegramPaymentBotService
        TelegramPaymentBotService.stop_polling()
    except Exception:
        pass
    logger.info("DevStartBridge backend to'xtatildi.")
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("PRAGMA wal_checkpoint(PASSIVE)"))
    except Exception:
        pass


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="DevStartBridge — web va mobil ilovalar uchun yagona, markazlashgan REST API platformasi.",
    version=settings.VERSION,
    docs_url=None,       # Ochiq public docs o'chirildi (himoyalangan alohida marshrutga o'tkazildi)
    redoc_url=None,      # Ochiq public redoc o'chirildi
    openapi_url=None,    # Ochiq openapi.json o'chirildi
    openapi_tags=openapi_tags,
    lifespan=lifespan,
    swagger_ui_parameters={
        "persistAuthorization": True,
        "displayRequestDuration": True,
        "filter": True
    }
)

# CORS sozlamalari (Subdomainlararo muloqot va credentials qo'llab-quvvatlash)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(.*\.)?localhost(:\d+)?|https?://(127\.0\.0\.1)(:\d+)?|https?://(.*\.)?devstartbridge\.uz",
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://api.localhost:8000",
        "http://mentor.localhost:8000",
        "http://manager.localhost:8000",
        f"http://{settings.ADMIN_SUBDOMAIN}.localhost:8000",
        f"http://{settings.MANAGER_SUBDOMAIN}.localhost:8000",
        f"http://{settings.API_SUBDOMAIN}.localhost:8000",
        "http://mkmkmkmkwoqqpsow.localhost:8000",
        "http://mkmkmkmkmkwoqqpsow.localhost:8000",
        "https://devstartbridge.uz",
        "http://devstartbridge.uz",
        "https://www.devstartbridge.uz",
        "http://www.devstartbridge.uz",
        "https://api.devstartbridge.uz",
        "http://api.devstartbridge.uz",
        "https://mkmkmkmkmkwoqqpsow.devstartbridge.uz",
        "http://mkmkmkmkmkwoqqpsow.devstartbridge.uz",
        "https://manager.devstartbridge.uz",
        "http://manager.devstartbridge.uz",
        "https://mentor.devstartbridge.uz",
        "http://mentor.devstartbridge.uz",
        "http://127.0.0.1:54976",
        "http://localhost:54976"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Subdomain Routing Middleware
def is_admin_host(host_header: str) -> bool:
    return host_header in [
        f"{settings.ADMIN_SUBDOMAIN}.localhost",
        f"{settings.ADMIN_SUBDOMAIN}.devstartbridge.uz",
        f"{settings.ADMIN_SUBDOMAIN}.{settings.MAIN_DOMAIN}",
        settings.ADMIN_SUBDOMAIN,
        "mkmkmkmkmkwoqqpsow.devstartbridge.uz",
        "mkmkmkmkmkwoqqpsow.localhost",
        "mkmkmkmkmkwoqqpsow",
        "mkmkmkmkwoqqpsow.devstartbridge.uz",
        "mkmkmkmkwoqqpsow.localhost",
        "mkmkmkmkwoqqpsow",
        "admin.devstartbridge.uz",
        "admin.localhost",
        "admin"
    ]

def get_404_target(request: Request) -> str:
    host = request.headers.get("host", "").lower()
    if "devstartbridge.uz" in host:
        scheme = request.headers.get("x-forwarded-proto", request.url.scheme) or "https"
        return f"{scheme}://devstartbridge.uz/404"
    port_suffix = f":{request.url.port}" if request.url.port else ""
    return f"{request.url.scheme}://localhost{port_suffix}/404"

@app.middleware("http")
async def subdomain_routing_middleware(request: Request, call_next):
    host_header = request.headers.get("host", "").split(":")[0].lower()
    path = request.url.path

    # 1. Admin Subdomain: mkmkmkmkmkwoqqpsow.devstartbridge.uz, mkmkmkmkmkwoqqpsow.localhost
    if is_admin_host(host_header):
        if path == "/site-preview" or (path == "/" and request.query_params.get("edit_mode")):
            if os.path.exists("web/index.html"):
                return FileResponse("web/index.html")
        if path in ["/", "/admin", "/admin/", "/admin.html"]:
            if os.path.exists("web/admin.html"):
                return FileResponse("web/admin.html")
        return await call_next(request)

    # 2. Manager & Mentor Subdomain: manager.devstartbridge.uz, manager.localhost
    is_mentor_subdomain = host_header in [
        f"{settings.MANAGER_SUBDOMAIN}.localhost",
        f"{settings.MANAGER_SUBDOMAIN}.devstartbridge.uz",
        f"{settings.MANAGER_SUBDOMAIN}.{settings.MAIN_DOMAIN}",
        settings.MANAGER_SUBDOMAIN,
        "manager.devstartbridge.uz",
        "manager.localhost",
        "manager",
        "mentor.devstartbridge.uz",
        "mentor.localhost",
        "mentor"
    ]
    if is_mentor_subdomain:
        if path in ["/", "/mentor", "/mentor/", "/mentor.html"]:
            if os.path.exists("web/mentor.html"):
                return FileResponse("web/mentor.html")
        return await call_next(request)

    # 3. API Subdomain: api.devstartbridge.uz, api.localhost
    is_api_subdomain = host_header in [
        f"{settings.API_SUBDOMAIN}.localhost",
        f"{settings.API_SUBDOMAIN}.devstartbridge.uz",
        f"{settings.API_SUBDOMAIN}.{settings.MAIN_DOMAIN}",
        settings.API_SUBDOMAIN,
        "api.devstartbridge.uz",
        "api.localhost",
        "api"
    ]
    if is_api_subdomain:
        if path == "/":
            accept = request.headers.get("accept", "")
            if "text/html" in accept and "application/json" not in accept:
                # Brauzer orqali ochilganda to'g'ridan-to'g'ri Swagger UI ga yo'naltirish
                return RedirectResponse(url="/docs", status_code=302)
            return JSONResponse({
                "service": "DevStartBridge Central API Gateway",
                "version": settings.VERSION,
                "docs": "/docs",
                "api_v1": settings.API_V1_STR,
                "status": "online"
            })
        if path.startswith("/v1/"):
            request.scope["path"] = f"/api{path}"
        return await call_next(request)

    # 4. Asosiy domen (devstartbridge.uz, localhost, 127.0.0.1):
    # Agar foydalanuvchi to'g'ridan-to'g'ri /admin yoki /mentor sahifalariga ruxsatsiz kirishga urinsa,
    # ular xavfsizlik maqsadida darhol katta saytga (bosh sahifaga) yo'naltiriladi!
    if path in ["/admin", "/admin/", "/admin.html", "/mentor", "/mentor/", "/mentor.html"]:
        return RedirectResponse(url="/", status_code=302)

    # Agar asosiy domenda (katta saytda) /api/ ga so'rov kelsa, uni api ga yo'naltiramiz (307 Temporary Redirect)
    if path.startswith("/api/"):
        port_suffix = f":{request.url.port}" if request.url.port else ""
        query_str = f"?{request.url.query}" if request.url.query else ""
        if "devstartbridge.uz" in host_header:
            scheme = request.headers.get("x-forwarded-proto", request.url.scheme) or "https"
            return RedirectResponse(
                url=f"{scheme}://api.devstartbridge.uz{path}{query_str}",
                status_code=307
            )
        elif "localhost" in host_header or "127.0.0.1" in host_header:
            api_host = f"api.localhost{port_suffix}"
            return RedirectResponse(
                url=f"{request.url.scheme}://{api_host}{path}{query_str}",
                status_code=307
            )
        else:
            api_host = f"api.{host_header}"
            return RedirectResponse(
                url=f"{request.url.scheme}://{api_host}{path}{query_str}",
                status_code=307
            )

    # Agar asosiy domenda /docs yoki /redoc ochilsa, api ga yo'naltiramiz
    if path in ["/docs", "/redoc"]:
        port_suffix = f":{request.url.port}" if request.url.port else ""
        if "devstartbridge.uz" in host_header:
            scheme = request.headers.get("x-forwarded-proto", request.url.scheme) or "https"
            return RedirectResponse(
                url=f"{scheme}://api.devstartbridge.uz{path}",
                status_code=302
            )
        elif "localhost" in host_header or "127.0.0.1" in host_header:
            return RedirectResponse(
                url=f"{request.url.scheme}://api.localhost{port_suffix}{path}",
                status_code=302
            )
        else:
            return RedirectResponse(
                url=f"{request.url.scheme}://api.{host_header}{path}",
                status_code=302
            )

    return await call_next(request)

# Maxsus 404, 403, 401 va Redirect Xatoliklar Handlerlari (Chiroyli 404 Page)
@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    target_404 = get_404_target(request)

    # 301, 302, 303, 307 Redirectlarni to'g'ridan-to'g'ri manzilga yo'naltirish
    if exc.status_code in [301, 302, 303, 307, 308]:
        headers = getattr(exc, "headers", {}) or {}
        location = headers.get("Location") or target_404
        return RedirectResponse(url=location, status_code=exc.status_code)

    if exc.status_code == 401:
        headers = getattr(exc, "headers", None) or {}
        accept_header = request.headers.get("accept", "")
        if request.url.path.startswith("/api/"):
            return JSONResponse(status_code=401, content={"detail": exc.detail}, headers=headers)
        # Brauzer so'rovi bo'lsa (bekor qilinsa yoki xato bo'lsa), qora JSON o'rniga avtomatik 404 ga o'tkazish
        if "text/html" in accept_header or "*/*" in accept_header:
            html_cancel_redirect = f"""<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="utf-8">
  <title>404 — Sahifa Topilmadi</title>
  <meta http-equiv="refresh" content="0; url={target_404}">
  <script>window.location.replace("{target_404}");</script>
</head>
<body style="background:#f4f9fd; font-family:sans-serif; text-align:center; padding-top:100px;">
  <p>Sahifa topilmadi. Yo'naltirilmoqda... <a href="{target_404}">{target_404}</a></p>
</body>
</html>"""
            return HTMLResponse(content=html_cancel_redirect, status_code=401, headers=headers)
        return JSONResponse(status_code=401, content={"detail": exc.detail}, headers=headers)

    if exc.status_code == 403:
        accept_header = request.headers.get("accept", "")
        if request.url.path.startswith("/api/") or "application/json" in accept_header:
            return JSONResponse(status_code=403, content={"detail": exc.detail or "Kirish taqiqlangan (Forbidden)"})
        # Boshqa Gmail yoki ruxsatsiz hisob bo'lsa brauzerda avtomatik 404 ga yo'naltirish
        if "text/html" in accept_header or "*/*" in accept_header:
            return RedirectResponse(url=target_404, status_code=302)
        if os.path.exists("web/404.html"):
            return FileResponse("web/404.html", status_code=404)
        return RedirectResponse(url=target_404, status_code=302)

    if exc.status_code == 404:
        accept_header = request.headers.get("accept", "")
        # API so'rovlari yoki JSON kutayotgan mijozlar uchun JSON qaytaramiz
        if request.url.path.startswith("/api/") or "application/json" in accept_header:
            return JSONResponse(status_code=404, content={"detail": exc.detail or "Marshrut topilmadi (Not Found)"})
        # Veb brauzer so'rovlari uchun pixel-perfect chiroyli 404.html sahifasini ko'rsatamiz
        if os.path.exists("web/404.html"):
            return FileResponse("web/404.html", status_code=404)
        return HTMLResponse("<h1>404 - Sahifa topilmadi</h1><p><a href='/'>Bosh sahifa</a></p>", status_code=404)

    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

# Kiberxavfsizlik HTTP Headerlari Middleware (OWASP Standarti)
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    if request.url.path.endswith((".js", ".css", ".html")) or request.url.path in ["/admin", "/admin.html", "/mentor", "/mentor.html", "/"]:
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

# Yagona API marshrutlarini ulash
app.include_router(api_router, prefix=settings.API_V1_STR)

from app.api.v1.endpoints import presentations
app.include_router(presentations.router)  # /presentations/generate va boshqa qisqa havolalar uchun


# Veb-sayt statik fayllari va marshrutlari
if os.path.exists("web"):
    app.mount("/web", StaticFiles(directory="web", html=True), name="web")

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

os.makedirs("exports", exist_ok=True)
app.mount("/exports", StaticFiles(directory="exports"), name="exports")

@app.get("/style.css", include_in_schema=False)
def get_root_css():
    if os.path.exists("web/style.css"):
        return FileResponse("web/style.css", media_type="text/css")
    return JSONResponse({"detail": "Not found"}, status_code=404)

@app.get("/app.js", include_in_schema=False)
def get_root_js():
    if os.path.exists("web/app.js"):
        return FileResponse("web/app.js", media_type="application/javascript")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/in-place-editor.js", include_in_schema=False)
def get_root_editor_js():
    if os.path.exists("web/in-place-editor.js"):
        return FileResponse("web/in-place-editor.js", media_type="application/javascript")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/admin.css", include_in_schema=False)
def get_root_admin_css():
    if os.path.exists("web/admin.css"):
        return FileResponse("web/admin.css", media_type="text/css")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/admin.js", include_in_schema=False)
def get_root_admin_js():
    if os.path.exists("web/admin.js"):
        return FileResponse("web/admin.js", media_type="application/javascript")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/site-preview", include_in_schema=False)
def get_site_preview():
    if os.path.exists("web/index.html"):
        return FileResponse("web/index.html")
    return JSONResponse({"detail": "Not found"}, status_code=404)


# ==============================================================================
# HIMOYALANGAN API DOKUMENTATSIYASI (FAQAT ADMIN VA MUTAXASSISLAR UCHUN)
# Boshqa Gmail yoki ruxsatsiz hisoblar uchun butunlay yopiq
# ==============================================================================
docs_security = HTTPBasic(auto_error=False)


def is_allowed_docs_account(user: User, db: Session) -> bool:
    if not user or not user.is_active:
        return False

    # 1. Super Admin (+998934472477 yoki is_superuser)
    if user.is_superuser or user.phone == "+998934472477":
        return True

    # 2. ALLOWED_ADMIN_EMAILS oq ro'yxatidagi ma'murlar
    user_email = (user.email or "").strip().lower()
    allowed_emails = [e.lower() for e in settings.ALLOWED_ADMIN_EMAILS if e]
    if user_email and user_email in allowed_emails:
        return True

    # 3. Mutaxassislar bo'limida ro'yxatdan o'tgan mutaxassislar (SpecialistProfile yoki tegishli rol)
    role_val = user.role.value if hasattr(user.role, 'value') else str(user.role)
    if role_val in ["SUPER_ADMIN", "ADMIN", "DEVELOPER", "MANAGER", "SPECIALIST"]:
        spec = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == user.id).first()
        if spec or role_val in ["SUPER_ADMIN", "ADMIN", "DEVELOPER", "MANAGER"]:
            return True

    return False


def verify_docs_authorized_user(
    request: Request,
    credentials: Optional[HTTPBasicCredentials] = Depends(docs_security),
    db: Session = Depends(get_db)
) -> User:
    # 1. Cookie, Header yoki Query token orqali tekshirish
    token = (
        request.cookies.get("access_token")
        or request.cookies.get("devstart_admin_token")
        or request.query_params.get("token")
    )
    if not token and request.headers.get("Authorization"):
        auth_hdr = request.headers.get("Authorization", "")
        if auth_hdr.startswith("Bearer "):
            token = auth_hdr[7:].strip()

    if token:
        payload = decode_access_token(token)
        if payload:
            user_id = payload.get("sub")
            if user_id:
                try:
                    u = db.query(User).filter(User.id == int(user_id)).first()
                    if u and is_allowed_docs_account(u, db):
                        return u
                except Exception:
                    pass

    # 2. HTTP Basic Auth orqali tekshirish (brauzer login dialogi)
    if credentials:
        ident = (credentials.username or "").strip()
        pwd = (credentials.password or "").strip()

        clean_digits = re.sub(r'\D', '', ident)
        possible_phones = [ident]
        if clean_digits:
            possible_phones.extend([f"+{clean_digits}", clean_digits])
            if clean_digits.startswith("998") and len(clean_digits) == 12:
                possible_phones.append(f"+{clean_digits}")
                possible_phones.append(clean_digits[3:])
            elif len(clean_digits) == 9:
                possible_phones.append(f"+998{clean_digits}")

        u = db.query(User).filter(
            or_(
                User.email.ilike(ident),
                User.phone.in_(possible_phones),
                User.phone == ident
            )
        ).first()

        if u and u.hashed_password and verify_password(pwd, u.hashed_password):
            if is_allowed_docs_account(u, db):
                return u
            else:
                logger.warning(f"Boshqa Gmail yoki ruxsat etilmagan hisob orqali docs ga urinish: {u.email or u.phone}")
                # Parol login to'g'ri bo'lmasa yoki boshqa gmail bo'lsa 404 ga o'tsin avto
                raise HTTPException(
                    status_code=status.HTTP_302_FOUND,
                    headers={"Location": get_404_target(request)}
                )
        else:
            logger.warning(f"Docs login/parol xato: {ident}")
            # Parol login to'g'ri bo'lmasa 404 ga o'tsin avto
            raise HTTPException(
                status_code=status.HTTP_302_FOUND,
                headers={"Location": get_404_target(request)}
            )

    # 3. Tizimga kirmagan bo'lsa, brauzerdan login so'rash (eskisi: brauzer Basic Auth oynasi)
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="DevStartBridge API Dokumentatsiyasi yopiq. Kirish uchun ruxsat etilgan ma'mur yoki mutaxassis hisobi talab etiladi.",
        headers={"WWW-Authenticate": 'Basic realm="DevStartBridge Protected API Documentation"'}
    )


@app.get("/docs", include_in_schema=False)
async def get_swagger_documentation(user: User = Depends(verify_docs_authorized_user)):
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=f"{settings.PROJECT_NAME} — API Dokumentatsiyasi",
        swagger_favicon_url="/favicon.ico",
        swagger_ui_parameters={
            "persistAuthorization": True,
            "displayRequestDuration": True,
            "filter": True
        }
    )


@app.get("/redoc", include_in_schema=False)
async def get_redoc_documentation(user: User = Depends(verify_docs_authorized_user)):
    return get_redoc_html(
        openapi_url="/openapi.json",
        title=f"{settings.PROJECT_NAME} — ReDoc Dokumentatsiyasi",
        redoc_favicon_url="/favicon.ico"
    )


@app.get("/openapi.json", include_in_schema=False)
async def get_openapi_schema(user: User = Depends(verify_docs_authorized_user)):
    return JSONResponse(
        get_openapi(
            title=settings.PROJECT_NAME,
            version=settings.VERSION,
            description="DevStartBridge — web va mobil ilovalar uchun yagona, markazlashgan REST API platformasi.",
            routes=app.routes,
            tags=openapi_tags
        )
    )


@app.get("/logo.svg", include_in_schema=False)
def get_root_logo():
    if os.path.exists("web/logo.svg"):
        return FileResponse("web/logo.svg", media_type="image/svg+xml")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/favicon.ico", include_in_schema=False)
def get_favicon():
    if os.path.exists("web/favicon.ico"):
        return FileResponse("web/favicon.ico", media_type="image/x-icon")
    if os.path.exists("web/logo-icon.png"):
        return FileResponse("web/logo-icon.png", media_type="image/png")
    return JSONResponse({"detail": "Not found"}, status_code=204)


@app.get("/favicon.png", include_in_schema=False)
@app.get("/logo-icon.png", include_in_schema=False)
def get_favicon_png():
    if os.path.exists("web/logo-icon.png"):
        return FileResponse("web/logo-icon.png", media_type="image/png")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/scorecard-illustration.png", include_in_schema=False)
def get_root_scorecard_img():
    if os.path.exists("web/scorecard-illustration.png"):
        return FileResponse("web/scorecard-illustration.png", media_type="image/png")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/auth-illustration.png", include_in_schema=False)
def get_root_auth_img():
    if os.path.exists("web/auth-illustration.png"):
        return FileResponse("web/auth-illustration.png", media_type="image/png")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/privacy", include_in_schema=False)
@app.get("/privacy.html", include_in_schema=False)
def get_privacy_page():
    if os.path.exists("web/privacy.html"):
        return FileResponse("web/privacy.html")
    return JSONResponse({"detail": "Maxfiylik sahifasi topilmadi"}, status_code=404)


@app.get("/terms", include_in_schema=False)
@app.get("/terms.html", include_in_schema=False)
def get_terms_page():
    if os.path.exists("web/privacy.html"):
        return FileResponse("web/privacy.html")
    return JSONResponse({"detail": "Foydalanish shartlari sahifasi topilmadi"}, status_code=404)


@app.get("/admin", include_in_schema=False)
@app.get("/admin.html", include_in_schema=False)
def get_admin_page(request: Request):
    host_header = request.headers.get("host", "").split(":")[0].lower()
    if is_admin_host(host_header):
        if os.path.exists("web/admin.html"):
            return FileResponse("web/admin.html")
        return JSONResponse({"detail": "Admin sahifasi topilmadi"}, status_code=404)
    # Asosiy domenda /admin ga kirilsa asosiy saytga qaytariladi
    return RedirectResponse(url="https://devstartbridge.uz/" if "devstartbridge.uz" in host_header else "/", status_code=302)


@app.get("/404", include_in_schema=False)
@app.get("/404.html", include_in_schema=False)
def get_404_page():
    if os.path.exists("web/404.html"):
        return FileResponse("web/404.html", status_code=404)
    return HTMLResponse("<h1>404 - Sahifa topilmadi</h1><p><a href='/'>Bosh sahifa</a></p>", status_code=404)


@app.get("/mentor", include_in_schema=False)
@app.get("/mentor.html", include_in_schema=False)
def get_mentor_page(request: Request):
    host_header = request.headers.get("host", "").split(":")[0].lower()
    if host_header in [f"{settings.MANAGER_SUBDOMAIN}.localhost", f"{settings.MANAGER_SUBDOMAIN}.devstartbridge.uz", settings.MANAGER_SUBDOMAIN, "mentor.localhost", "mentor", "mentor.devstartbridge.uz", "manager.devstartbridge.uz"]:
        if os.path.exists("web/mentor.html"):
            return FileResponse("web/mentor.html")
        if os.path.exists("web/404.html"):
            return FileResponse("web/404.html", status_code=404)
        return JSONResponse({"detail": "Mentor sahifasi topilmadi"}, status_code=404)
    # Asosiy domenda /mentor ga kirilsa asosiy saytga qaytariladi
    return RedirectResponse(url="https://devstartbridge.uz/" if "devstartbridge.uz" in host_header else "/", status_code=302)


@app.get("/mentor.css", include_in_schema=False)
def get_root_mentor_css():
    if os.path.exists("web/mentor.css"):
        return FileResponse("web/mentor.css", media_type="text/css")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/mentor.js", include_in_schema=False)
def get_root_mentor_js():
    if os.path.exists("web/mentor.js"):
        return FileResponse("web/mentor.js", media_type="application/javascript")
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.get("/index.html", include_in_schema=False)
def get_root_index_page():
    if os.path.exists("web/index.html"):
        return FileResponse("web/index.html")
    return JSONResponse({"detail": "Asosiy sahifa topilmadi"}, status_code=404)


@app.get("/", tags=["Tizim Holati"])
def root(request: Request):
    """
    Subdomainlarga qarab tegishli panel yoki asosiy saytni uzatish:
    - mkmkmkmkmkwoqqpsow.devstartbridge.uz -> Admin Panel
    - manager.devstartbridge.uz -> Menejer / Mentor Portali
    - api.devstartbridge.uz -> API Holati / Docs
    - devstartbridge.uz -> Asosiy foydalanuvchilar sayti (index.html)
    """
    host_header = request.headers.get("host", "").split(":")[0].lower()

    if is_admin_host(host_header):
        if os.path.exists("web/admin.html"):
            return FileResponse("web/admin.html")

    if host_header in [f"{settings.MANAGER_SUBDOMAIN}.localhost", f"{settings.MANAGER_SUBDOMAIN}.devstartbridge.uz", settings.MANAGER_SUBDOMAIN, "mentor.localhost", "mentor", "mentor.devstartbridge.uz", "manager.devstartbridge.uz"]:
        if os.path.exists("web/mentor.html"):
            return FileResponse("web/mentor.html")

    if host_header in [f"{settings.API_SUBDOMAIN}.localhost", f"{settings.API_SUBDOMAIN}.devstartbridge.uz", settings.API_SUBDOMAIN, "api.devstartbridge.uz"]:
        return JSONResponse({
            "service": "DevStartBridge Central API",
            "docs": "/docs",
            "api_v1": settings.API_V1_STR,
            "status": "online"
        })

    accept = request.headers.get("accept", "")
    if "text/html" in accept and "application/json" not in accept and os.path.exists("web/index.html"):
        return FileResponse("web/index.html")

    is_prod = "devstartbridge.uz" in host_header
    admin_url = "https://mkmkmkmkmkwoqqpsow.devstartbridge.uz/" if is_prod else f"http://{settings.ADMIN_SUBDOMAIN}.localhost:8000/"
    manager_url = "https://manager.devstartbridge.uz/" if is_prod else f"http://{settings.MANAGER_SUBDOMAIN}.localhost:8000/"
    api_url = "https://api.devstartbridge.uz/" if is_prod else f"http://{settings.API_SUBDOMAIN}.localhost:8000/"

    return JSONResponse({
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "online",
        "active_database": active_db_type,
        "website_url": "/web",
        "documentation_swagger": "/docs",
        "documentation_redoc": "/redoc",
        "api_v1_prefix": settings.API_V1_STR,
        "unified_platform": "Web va Mobil qurilmalar uchun yagona backend va yagona API",
        "subdomains": {
            "admin": admin_url,
            "manager": manager_url,
            "api": api_url
        },
        "test_credentials": {
            "founder": {
                "phone": "+998 91 234 57 89",
                "email": "founder@devstart.uz",
                "password": "founder123",
                "sms_test_code": "5555"
            },
            "specialist": {
                "phone": "+998 90 111 11 11",
                "email": "sardor@devstart.uz",
                "password": "spec123",
                "sms_test_code": "5555"
            }
        }
    })
