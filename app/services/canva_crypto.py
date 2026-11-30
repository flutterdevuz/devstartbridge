import base64
import hashlib
import os
import secrets
from typing import Tuple
from cryptography.fernet import Fernet
from app.config import settings


def _get_fernet() -> Fernet:
    """Fernet shifrlash kalitini yaratish yoki mavjudidan foydalanish."""
    raw_key = settings.CANVA_ENCRYPTION_KEY or settings.SECRET_KEY
    # SHA256 orqali 32 baytli deterministik kalit hosil qilib, uni base64 qilamiz
    key_bytes = hashlib.sha256(raw_key.encode("utf-8")).digest()
    fernet_key = base64.urlsafe_b64encode(key_bytes)
    return Fernet(fernet_key)


def encrypt_token(plain_token: str) -> str:
    """Canva access yoki refresh tokenni bazaga shifrlangan holda saqlash."""
    if not plain_token:
        return ""
    fernet = _get_fernet()
    encrypted = fernet.encrypt(plain_token.encode("utf-8"))
    return encrypted.decode("utf-8")


def decrypt_token(encrypted_token: str) -> str:
    """Bazadan olingan shifrlangan tokenni asliga qaytarish."""
    if not encrypted_token:
        return ""
    try:
        fernet = _get_fernet()
        decrypted = fernet.decrypt(encrypted_token.encode("utf-8"))
        return decrypted.decode("utf-8")
    except Exception:
        return ""


def generate_pkce_pair() -> Tuple[str, str]:
    """
    Canva OAuth 2.0 PKCE (Proof Key for Code Exchange) yaratish.
    code_verifier: 43 dan 128 belgigacha bo'lgan URL-safe tasodifiy matn.
    code_challenge: code_verifier'ning SHA-256 xeshi (Base64URL padding '=' siz).
    """
    # 64 bayt = taxminan 86 ta URL-safe belgi (PKCE standartiga to'liq mos: 43-128 oralig'i)
    code_verifier = secrets.token_urlsafe(64)
    # SHA-256 xeshini hisoblaymiz
    digest = hashlib.sha256(code_verifier.encode("ascii")).digest()
    # Base64URL ga o'tkazib, '=' paddinglarni olib tashlaymiz
    code_challenge = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
    return code_verifier, code_challenge


def generate_oauth_state() -> str:
    """CSRF hujumlaridan himoyalanish uchun xavfsiz state yaratish."""
    return secrets.token_urlsafe(32)
