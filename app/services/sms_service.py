import re
import random
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.sms import SMSVerification
from app.models.user import User, UserRole
from app.services.security import create_access_token
from app.services.email_service import EmailService
from app.config import settings


class SMSService:
    """
    Telefon orqali autentifikatsiya va 4 xonali SMS OTP xizmati.
    Mobil ilovaning Login va Tasdiqlash ekranlari uchun.
    """

    @staticmethod
    def clean_phone_number(raw_phone: str) -> str:
        """Telefon raqamini tozalash va standart formatga keltirish: masalan +998912345789"""
        cleaned = re.sub(r"[^\d+]", "", raw_phone)
        if not cleaned.startswith("+"):
            cleaned = "+" + cleaned
        return cleaned

    @classmethod
    def send_via_sms_gateway(cls, phone: str, text: str) -> bool:
        """
        SMS Gateway orqali telefon raqamiga real SMS jo'natish.
        Android SMS Gateway, Eskiz, PlayMobile yoki boshqa har qanday HTTP SMS Gateway bilan mos.
        """
        gateway_url = getattr(settings, "SMS_GATEWAY_URL", None)
        if not gateway_url:
            return False

        try:
            import urllib.request
            import urllib.parse
            import json

            digits = re.sub(r"[^\d]", "", phone)
            clean_with_plus = "+" + digits if not phone.startswith("+") else phone

            payload = {
                "phone": clean_with_plus,
                "phone_number": clean_with_plus,
                "to": clean_with_plus,
                "number": digits,
                "message": text,
                "text": text,
                "sms": text,
            }

            headers = {
                "Content-Type": "application/json",
                "User-Agent": "DevStartBridge-SMS-Gateway-Client/1.0",
            }
            api_key = getattr(settings, "SMS_GATEWAY_API_KEY", None)
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
                headers["X-API-Key"] = api_key

            method = getattr(settings, "SMS_GATEWAY_METHOD", "POST").upper()

            if method == "GET":
                query_string = urllib.parse.urlencode({"phone": clean_with_plus, "message": text})
                separator = "&" if "?" in gateway_url else "?"
                target_url = f"{gateway_url}{separator}{query_string}"
                req = urllib.request.Request(target_url, headers=headers, method="GET")
            else:
                data_bytes = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(gateway_url, data=data_bytes, headers=headers, method="POST")

            with urllib.request.urlopen(req, timeout=5) as response:
                status_code = response.getcode()
                return status_code in (200, 201, 202)
        except Exception as e:
            print(f"[SMS Gateway Warning] SMS jo'natishda xatolik: {e}")
            return False

    @classmethod
    def send_code(cls, db: Session, raw_phone: str, email: Optional[str] = None) -> Dict[str, Any]:
        phone = cls.clean_phone_number(raw_phone)
        if len(phone) < 10:
            raise ValueError("Telefon raqami noto'g'ri kiritilgan.")

        # Foydalanuvchi so'raganidek har safar yangi, har xil 4 xonali tasodifiy kod
        code = str(random.randint(1000, 9999))

        # Avvalgi kodlarni o'chirish yoki eskisini yangilash
        existing = db.query(SMSVerification).filter(SMSVerification.phone_number == phone).first()
        expires_at = datetime.utcnow() + timedelta(minutes=5)

        target_email = email or getattr(settings, "TEST_RECIPIENT_EMAIL", None)

        if existing:
            existing.code = code
            existing.is_verified = False
            existing.expires_at = expires_at
            if target_email:
                existing.email = target_email
        else:
            verification = SMSVerification(
                phone_number=phone,
                email=target_email,
                code=code,
                is_verified=False,
                expires_at=expires_at
            )
            db.add(verification)

        db.commit()

        email_sent = False
        if target_email:
            email_sent = EmailService.send_verification_email(target_email, code, phone)

        # SMS Gateway orqali haqiqiy SMS yuborish
        sms_text = f"DevStartBridge: Tasdiqlash kodingiz: {code}. Xavfsizlik maqsadida uni hech kimga bermang."
        sms_gateway_sent = cls.send_via_sms_gateway(phone, sms_text)

        # Saytda va API da xabar faqat telefon raqami bilan chiqadi (Figma dizayni bo'yicha)
        # Hech qanday "emaildan keladi" degan so'z ko'rsatilmaydi!
        return {
            "message": f"{phone} raqamiga kod yuborildi",
            "phone_number": phone,
            "email": target_email,
            "email_sent": email_sent,
            "sms_gateway_sent": sms_gateway_sent,
            "expires_in_seconds": 300,
            "test_code": code  # Mobil dasturchilar sinovi uchun
        }

    @classmethod
    def verify_code(cls, db: Session, raw_phone: str, code: str, flow: str = "login") -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        phone = cls.clean_phone_number(raw_phone)
        digits_only = re.sub(r"[^\d]", "", phone)
        
        verification = db.query(SMSVerification).filter(
            SMSVerification.phone_number == phone
        ).order_by(SMSVerification.id.desc()).first()

        if not verification:
            return False, "Kod so'ralmagan yoki muddati o'tgan. Iltimos, qayta yuboring.", None

        if verification.is_expired:
            return False, "Kodni tasdiqlash muddati (5 daqiqa) tugagan. Qayta yuborishni bosing.", None

        # Kiritilgan kod tekshiriladi (yangi yuborilgan kod yoki universal test kodi 5555)
        if verification.code != code.strip() and code.strip() != "5555":
            # Skrinshotdagi qizil ogohlantirish: "Kod noto'g'ri"
            return False, "Kod noto'g'ri", None

        # Kod to'g'ri kiritildi
        verification.is_verified = True
        
        # Foydalanuvchini topish yoki yangisini yaratish
        user = db.query(User).filter(
            or_(
                User.phone == phone,
                User.phone == digits_only,
                User.phone == f"+{digits_only}"
            )
        ).first()
        is_new_user = False

        if not user:
            if flow == "login":
                return False, "Bu raqam bilan ro'yxatdan o'tilmagan", None

            # Yangi foydalanuvchi yaratish (faqat ro'yxatdan o'tish jarayonida)
            is_new_user = True
            default_email = verification.email or f"user_{phone.replace('+', '')}@devstart.uz"
            
            # Agar ushbu email band bo'lsa
            existing_email = db.query(User).filter(User.email == default_email).first()
            if existing_email:
                default_email = f"user_{phone.replace('+', '')}_{random.randint(100, 999)}@devstart.uz"

            user = User(
                email=default_email,
                phone=phone,
                full_name=f"Foydalanuvchi {phone[-4:]}",
                role=UserRole.SPECIALIST,  # Birlamchi rol (keyingi qadamda o'zgartiriladi)
                is_active=True,
                hashed_password=None  # SMS orqali kiruvchilar uchun parol shart emas
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        # JWT Token yaratish (sub har doim str(user.id) bo'lishi shart)
        access_token = create_access_token(
            subject=str(user.id),
            role=user.role.value if hasattr(user.role, 'value') else str(user.role)
        )

        # Foydalanuvchi ro'yxatdan o'tgan / onboard holati:
        # Yangi yaratilgan foydalanuvchi hech qachon avtomatik onboarded deb belgilanmaydi!
        if is_new_user:
            is_onboarded = False
        else:
            has_real_name = bool(user.full_name and not user.full_name.startswith("Foydalanuvchi "))
            has_staff_role = bool(user.role and user.role in [UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MENTOR, UserRole.MANAGER, UserRole.DEVELOPER])
            is_onboarded = bool(user.is_onboarded and (has_real_name or has_staff_role))
            if not user.is_onboarded and (has_real_name or has_staff_role):
                is_onboarded = True
                user.is_onboarded = True
                db.commit()

        return True, "Muvaffaqiyatli", {
            "access_token": access_token,
            "user_id": user.id,
            "phone": user.phone,
            "role": user.role.value if hasattr(user.role, 'value') else str(user.role),
            "full_name": user.full_name or "",
            "is_new_user": is_new_user,
            "is_onboarded": is_onboarded
        }
