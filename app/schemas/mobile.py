from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from app.models.user import UserRole
from app.models.project import ProjectStage
from app.schemas.evaluation import ProjectEvaluationResponse
from app.schemas.project import ProjectRoleResponse, ProjectResponse
from app.schemas.stats import SpecialistMatchResult


# --- 1. Mobil SMS OTP Sxemalari ---

class PhoneSendCodeRequest(BaseModel):
    phone_number: str = Field(..., example="+998 91 234 57 89", description="Foydalanuvchi telefon raqami")
    email: Optional[str] = Field(None, example="user@gmail.com", description="Ixtiyoriy email (bepul kod olish uchun)")
    flow: Optional[str] = Field("login", example="login", description="'login' (standart) yoki 'register'")


class PhoneSendCodeResponse(BaseModel):
    message: str = Field(..., example="+998912345789 raqamiga kod yuborildi")
    phone_number: str
    email: Optional[str] = None
    email_sent: Optional[bool] = False
    expires_in_seconds: int = 300
    test_code: Optional[str] = Field(None, example="5555", description="Mobil testlash uchun test kod")


class PhoneVerifyCodeRequest(BaseModel):
    phone_number: str = Field(..., example="+998 91 234 57 89")
    code: str = Field(..., min_length=4, max_length=6, example="5555", description="4 xonali SMS kod")
    flow: Optional[str] = Field("login", example="login", description="'login' (standart) yoki 'register'")


class PhoneVerifyCodeResponse(BaseModel):
    message: str = Field(..., example="Muvaffaqiyatli")
    access_token: str
    token_type: str = "bearer"
    user_id: int
    phone: Optional[str] = None
    role: str
    full_name: str
    is_new_user: bool
    is_onboarded: bool


# --- 2. Mobil Rol Tanlash Sxemalari ---

class RoleSelectionRequest(BaseModel):
    role: UserRole = Field(
        ...,
        description="Foydalanuvchi roli: 'FOUNDER' (Startup egasiman) yoki 'SPECIALIST' (Jamoa qidiryapman)"
    )


class RoleSelectionResponse(BaseModel):
    message: str
    user_id: int
    role: UserRole
    next_step: str = Field(..., example="onboarding_startup" or "onboarding_specialist")


# --- 3. Mobil Onboarding Metadatalari (Chips) ---

class MetadataItem(BaseModel):
    id: str
    label: str
    is_default: bool = False


class MobileMetadataResponse(BaseModel):
    categories: List[str]  # Fintech, Edtech, AI, SaaS, E-commerce, HealthTech, etc.
    audiences: List[str]   # Yoshlar, Talabalar, Ota-onalar, OTM'lar, Bank, Shifoxona, Kinoteatr, Boshqa
    stages: List[Dict[str, str]]  # G'oya, MVP, Prototi..., O'sish


# --- 4. Mobil Startup Onboarding (30 soniya) ---

class MobileStartupOnboardingRequest(BaseModel):
    # Step 1/3: Startup haqida
    title: str = Field(..., example="EduPay", description="Startup nomi")
    description: str = Field(..., example="O'quv markazlari va talabalar uchun avtomatlashtirilgan to'lov va kurs boshqaruv tizimi.", description="Tavsif")
    category: str = Field(..., example="Edtech", description="Asosiy kategoriya")
    categories_list: List[str] = Field(default=[], example=["Edtech", "Fintech"])

    # Step 2/3: Auditoriya va bosqich
    target_audience: str = Field(..., example="Talabalar", description="Maqsadli auditoriya")
    audiences_list: List[str] = Field(default=[], example=["Talabalar", "Yoshlar"])
    stage: ProjectStage = Field(default=ProjectStage.MVP, description="Bosqich: IDEA, MVP, PROTOTYPE, GROWTH")
    mvp_duration_weeks: int = Field(default=4, description="MVP davri (haftalarda)")


class MobileStartupOnboardingResponse(BaseModel):
    # Step 3/3: AI jamoani tuzadi
    message: str = "Startup muvaffaqiyatli yaratildi va AI tomonidan to'liq tahlil qilindi."
    project: ProjectResponse
    evaluation: ProjectEvaluationResponse
    roles: List[ProjectRoleResponse]
    top_matches: List[SpecialistMatchResult]


# --- 5. Ilovani Yuklab Olish va Platforma Ma'lumotlari ---

class ContactInfo(BaseModel):
    email: str = "startupbridge@gmail.com"
    phone: str = "+998 91 234 56 78"
    support_telegram: Optional[str] = "@devstart_support"


class AppDownloadInfo(BaseModel):
    title: str = "Ilovani yuklab olish"
    subtitle: str = "Rolingizni tanlang — qolganini sun'iy intellekt bilan birga hal qilamiz."
    buttons: List[Dict[str, str]] = [
        {"action": "find_team", "label": "Jamoa topish >"},
        {"action": "join_team", "label": "Jamoaga qo'shilish"}
    ]
    google_play_url: Optional[str] = "https://play.google.com/store/apps/details?id=uz.devstart.bridge"
    app_store_url: Optional[str] = "https://apps.apple.com/app/devstartbridge/id123456789"


class PlatformFooterInfoResponse(BaseModel):
    project_name: str = "DevStartBridge"
    copyright_text: str = "© 2026 DevStartBridge. Barcha huquqlar himoyalangan."
    contacts: ContactInfo
    privacy_policy_url: str = "/api/v1/platform/privacy-policy"
    app_download: AppDownloadInfo
