import re
from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.config import settings
from app.models.user import User, UserRole
from app.schemas.auth import Token, LoginRequest
from app.schemas.user import UserCreate, UserResponse
from app.schemas.mobile import (
    PhoneSendCodeRequest, PhoneSendCodeResponse,
    PhoneVerifyCodeRequest, PhoneVerifyCodeResponse
)
from app.crud.crud_user import get_user_by_email, create_user
from app.services.security import verify_password, create_access_token
from app.services.sms_service import SMSService
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Autentifikatsiya (Email & Telefon)"])


# --- 1. Email va Parol Orqali Kirish / Ro'yxatdan o'tish ---

@router.post(
    "/register",
    response_model=Token,
    status_code=status.HTTP_201_CREATED,
    summary="Email orqali ro'yxatdan o'tish"
)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    if user_in.email:
        existing_user = get_user_by_email(db, email=user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ushbu email bilan allaqachon hisob mavjud."
            )

    user = create_user(db, user_in=user_in)
    access_token = create_access_token(
        subject=user.id,
        role=user.role.value,
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        email=user.email or "",
        role=user.role.value,
        full_name=user.full_name
    )


@router.post(
    "/login",
    response_model=Token,
    summary="Telefon raqam yoki email va parol orqali tizimga kirish"
)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    identifier = (login_data.login or login_data.phone or login_data.email or "").strip()
    if not identifier:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Telefon raqami yoki login kiritilishi shart."
        )

    clean_digits = re.sub(r'\D', '', identifier)
    possible_phones = [identifier]
    if clean_digits:
        possible_phones.extend([f"+{clean_digits}", clean_digits])
        if clean_digits.startswith("998") and len(clean_digits) == 12:
            possible_phones.append(f"+{clean_digits}")
            possible_phones.append(clean_digits[3:])
        elif len(clean_digits) == 9:
            possible_phones.append(f"+998{clean_digits}")
            possible_phones.append(f"998{clean_digits}")

    user = db.query(User).filter(
        or_(
            User.email.ilike(identifier),
            User.phone.in_(possible_phones),
            User.phone == identifier
        )
    ).first()

    if not user or not user.hashed_password or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telefon raqam (login) yoki parol noto'g'ri.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Hisob faolsizlantirilgan.")

    access_token = create_access_token(
        subject=user.id,
        role=user.role.value if hasattr(user.role, 'value') else str(user.role),
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        email=user.email or "",
        phone=user.phone or "",
        role=user.role.value if hasattr(user.role, 'value') else str(user.role),
        full_name=user.full_name
    )


@router.post(
    "/login/token",
    response_model=Token,
    summary="Swagger UI orqali kirish (OAuth2 Form)"
)
def login_for_swagger(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = get_user_by_email(db, email=form_data.username)
    if not user or not user.hashed_password or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email yoki parol noto'g'ri.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        subject=user.id,
        role=user.role.value,
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        email=user.email or "",
        role=user.role.value,
        full_name=user.full_name
    )


# --- 2. Telefon Raqami va 4 Xonali SMS OTP Orqali Kirish (Barcha qurilmalar uchun) ---

def _find_user_by_phone(db: Session, raw_phone: str) -> Optional[User]:
    clean_phone = SMSService.clean_phone_number(raw_phone)
    digits_only = re.sub(r"[^\d]", "", clean_phone)
    return db.query(User).filter(
        or_(
            User.phone == clean_phone,
            User.phone == digits_only,
            User.phone == f"+{digits_only}"
        )
    ).first()


@router.post(
    "/phone/send-code",
    response_model=PhoneSendCodeResponse,
    summary="Telefon raqamiga 4 xonali SMS kod yuborish (+998 91 234 57 89)"
)
def send_phone_code(req: PhoneSendCodeRequest, db: Session = Depends(get_db)):
    """
    Telefon raqamiga 4 xonali SMS kod jo'natadi.
    - flow == 'login': Raqam bazada bo'lishi shart. Agar bo'lmasa -> 404 "Bu raqam bilan ro'yxatdan o'tilmagan"
    - flow == 'register': Raqam bazada bo'lmasligi kerak. Agar bo'lsa -> 400 "Ushbu raqam allaqachon ro'yxatdan o'tgan"
    """
    flow = (getattr(req, "flow", None) or "login").lower().strip()
    existing_user = _find_user_by_phone(db, req.phone_number)

    if flow == "login":
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bu raqam bilan ro'yxatdan o'tilmagan"
            )
        if not existing_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ushbu hisob faolsizlantirilgan"
            )
    elif flow == "register":
        # Foydalanuvchi allaqachon mavjud bo'lsa ham xatolik bermaymiz.
        # SMS yuborilib, tasdiqlanganda to'g'ridan-to'g'ri tizimga kiritiladi.
        pass

    try:
        res = SMSService.send_code(db, req.phone_number, getattr(req, "email", None))
        return PhoneSendCodeResponse(**res)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/phone/verify-code",
    response_model=PhoneVerifyCodeResponse,
    summary="4 xonali SMS kodni tekshirish va JWT token olish"
)
def verify_phone_code(req: PhoneVerifyCodeRequest, db: Session = Depends(get_db)):
    """
    4 xonali kodni tekshiradi:
    - To'g'ri bo'lsa: `✔ Muvaffaqiyatli` holati va JWT access token qaytaradi.
    - Noto'g'ri bo'lsa: `✖ Kod noto'g'ri` (HTTP 400).
    """
    flow = (getattr(req, "flow", None) or "login").lower().strip()
    success, msg, data = SMSService.verify_code(db, req.phone_number, req.code, flow=flow)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=msg
        )
    return PhoneVerifyCodeResponse(message=msg, **data)


@router.post(
    "/phone/resend-code",
    response_model=PhoneSendCodeResponse,
    summary="SMS kodni qayta yuborish ('Qayta yuborish' tugmasi)"
)
def resend_phone_code(req: PhoneSendCodeRequest, db: Session = Depends(get_db)):
    flow = (getattr(req, "flow", None) or "login").lower().strip()
    existing_user = _find_user_by_phone(db, req.phone_number)

    if flow == "login":
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bu raqam bilan ro'yxatdan o'tilmagan"
            )
        if not existing_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ushbu hisob faolsizlantirilgan"
            )
    elif flow == "register":
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ushbu raqam allaqachon ro'yxatdan o'tgan"
            )

    try:
        res = SMSService.send_code(db, req.phone_number, getattr(req, "email", None))
        return PhoneSendCodeResponse(**res)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Joriy tizimga kirgan foydalanuvchi ma'lumotlari"
)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.post(
    "/logout",
    summary="Tizimdan chiqish ('Sozlamalar -> Chiqish')"
)
def logout(current_user: User = Depends(get_current_user)):
    return {"message": "Muvaffaqiyatli chiqildi."}
