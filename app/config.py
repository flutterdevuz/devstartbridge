import os
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "devstart_bridge.db"
DEFAULT_SQLITE_URL = f"sqlite:///{DB_FILE.as_posix()}"


class Settings(BaseSettings):
    PROJECT_NAME: str = "DevStartBridge API"
    PROJECT_DESCRIPTION: str = (
        "DevStartBridge — Sun'iy intellekt asosida startap g'oyalarini 10 ballik mezon bo'yicha "
        "tahlil qilish, yetishmayotgan rollarni aniqlash (Rol-xarita) va mos mutaxassislarni "
        "bog'lash uchun to'liq REST API platformasi."
    )
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # JWT Authentication
    SECRET_KEY: str = "devstartbridge-super-secret-key-change-in-production-random-jwt-token-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 kun

    # Database
    DATABASE_URL: str = DEFAULT_SQLITE_URL
    AUTO_FALLBACK_SQLITE: bool = True
    SQLITE_URL: str = DEFAULT_SQLITE_URL
    BASE_DIR: Path = BASE_DIR
    DB_FILE: Path = DB_FILE

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    # Subdomain konfiguratsiyasi
    ADMIN_SUBDOMAIN: str = os.getenv("ADMIN_SUBDOMAIN", "mkmkmkmkmkwoqqpsow")
    MANAGER_SUBDOMAIN: str = os.getenv("MANAGER_SUBDOMAIN", "manager")
    API_SUBDOMAIN: str = os.getenv("API_SUBDOMAIN", "api")
    MAIN_DOMAIN: str = os.getenv("MAIN_DOMAIN", "devstartbridge.uz")

    # Ruxsat etilgan admin / menejer email manzillari oq ro'yxati (Whitelist)
    ALLOWED_ADMIN_EMAILS: List[str] = [
        "kozimovmuhammadsodiq4472477@gmail.com",
        "admin@devstart.uz",
        "manager@devstart.uz",
        "dev@devstart.uz",
        "devstartmanager@gmail.com",
        "devstartdeveloper@gmail.com"
    ]

    # Server
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    RELOAD: bool = True

    # Email / SMTP Sozlamalari (Gmail orqali kod yuborish)
    SMTP_HOST: Optional[str] = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = "muhammadalibaxtiyorov288@gmail.com"
    SMTP_PASSWORD: Optional[str] = "ali.2012."
    SMTP_FROM_EMAIL: str = "muhammadalibaxtiyorov288@gmail.com"
    TEST_RECIPIENT_EMAIL: Optional[str] = "muhammadalibaxtiyorov288@gmail.com"

    # SMS Gateway Sozlamalari (Telefon raqamiga real SMS jo'natish)
    SMS_GATEWAY_URL: Optional[str] = None  # masalan: http://192.168.1.50:8080/v1/sms/send yoki https://api.sms-gateway.dev/send
    SMS_GATEWAY_API_KEY: Optional[str] = None
    SMS_GATEWAY_METHOD: str = "POST"  # POST yoki GET

    # Canva Connect API Sozlamalari (OAuth 2.0 PKCE & Designs API)
    CANVA_CLIENT_ID: Optional[str] = os.getenv("CANVA_CLIENT_ID", "AAHOGFZi-w0")
    CANVA_CLIENT_SECRET: Optional[str] = os.getenv("CANVA_CLIENT_SECRET", "")
    CANVA_REDIRECT_URI: str = os.getenv("CANVA_REDIRECT_URI", "https://api.devstartbridge.uz/api/v1/integrations/canva/callback")
    CANVA_SCOPES: str = "design:content:read design:content:write design:meta:read asset:read asset:write profile:read"
    CANVA_TOKEN_URL: str = "https://api.canva.com/rest/v1/oauth/token"
    CANVA_AUTH_URL: str = "https://www.canva.com/api/oauth/authorize"
    CANVA_REVOKE_URL: str = "https://api.canva.com/rest/v1/oauth/revoke"
    CANVA_API_BASE: str = "https://api.canva.com/rest/v1"
    CANVA_ENCRYPTION_KEY: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
