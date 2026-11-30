from typing import Generator, Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.services.security import decode_access_token
from app.crud.crud_user import get_user_by_id

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    auto_error=False
)


def get_current_user(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    # 1. Support X-User-Id header or demo_user_id param for seamless role switching & testing
    x_user_id = request.headers.get("X-User-Id") or request.query_params.get("demo_user_id")
    if x_user_id:
        try:
            uid = int(x_user_id)
            user = get_user_by_id(db, user_id=uid)
            if user and user.is_active:
                return user
        except (ValueError, TypeError):
            pass

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autentifikatsiya talab etiladi. Iltimos, tizimga kiring.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Yaroqsiz yoki muddati o'tgan token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id_str = payload.get("sub")
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token ma'lumotlari noto'g'ri.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        user_id = int(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token foydalanuvchi identifikatori yaroqsiz.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Foydalanuvchi topilmadi.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Foydalanuvchi hisobi faol emas.",
        )
    return user


def get_current_active_founder(
    current_user: User = Depends(get_current_user)
) -> User:
    if current_user.role not in [UserRole.FOUNDER, UserRole.ADMIN] and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ushbu amal faqat startap asoschilari (Founder) uchun ruxsat etilgan.",
        )
    return current_user


def get_current_active_specialist(
    current_user: User = Depends(get_current_user)
) -> User:
    if current_user.role not in [UserRole.SPECIALIST, UserRole.ADMIN] and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ushbu amal faqat mutaxassislar (Specialist) uchun ruxsat etilgan.",
        )
    return current_user


def get_current_user_optional(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Agar token yoki demo identifikator berilgan bo'lsa foydalanuvchini qaytaradi, aks holda None."""
    # 1. Header or query param support
    x_user_id = request.headers.get("X-User-Id") or request.query_params.get("demo_user_id")
    if x_user_id:
        try:
            uid = int(x_user_id)
            user = get_user_by_id(db, user_id=uid)
            if user and user.is_active:
                return user
        except (ValueError, TypeError):
            pass

    if not token:
        return None
    try:
        payload = decode_access_token(token)
        if not payload:
            return None
        user_id_str = payload.get("sub")
        if not user_id_str:
            return None
        user_id = int(user_id_str)
        user = get_user_by_id(db, user_id=user_id)
        if not user or not user.is_active:
            return None
        return user
    except Exception:
        return None
