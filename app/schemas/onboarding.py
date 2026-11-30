from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from app.models.user import UserRole
from app.models.project import ProjectStage
from app.schemas.user import SpecialistProfileResponse, UserResponse
from app.schemas.project import ProjectResponse, ProjectRoleResponse
from app.schemas.evaluation import ProjectEvaluationResponse
from app.schemas.stats import SpecialistMatchResult, ProjectRecommendationForSpecialist


class RoleSelectRequest(BaseModel):
    role: UserRole = Field(..., description="FOUNDER (Startup egasiman) yoki SPECIALIST (Jamoa qidiryapman)")


class RoleSelectResponse(BaseModel):
    message: str
    user_id: int
    role: UserRole
    next_step: str


class FounderOnboardingRequest(BaseModel):
    # Asoschi (Startapper) ma'lumotlari
    first_name: Optional[str] = Field(None, example="Sardor", description="Startap asoschisining ismi")
    last_name: Optional[str] = Field(None, example="Rahimov", description="Startap asoschisining familiyasi")

    # Step 1/3: Startup haqida
    title: str = Field(..., example="EduPay", description="Startup nomi")
    description: str = Field(..., example="O'quv markazlari va talabalar uchun to'lov tizimi.", description="Tavsif")
    category: str = Field(..., example="EdTech", description="Asosiy kategoriya")
    categories_list: List[str] = Field(default=[], example=["EdTech", "FinTech", "SaaS"])
    
    # Step 2/3: Auditoriya va bosqich
    target_audience: str = Field(..., example="Talabalar", description="Maqsadli auditoriya")
    audiences_list: List[str] = Field(default=[], example=["Talabalar", "OTM'lar"])
    stage: ProjectStage = Field(default=ProjectStage.MVP, description="Bosqich: IDEA, MVP, PROTOTYPE, GROWTH")
    
    problem_statement: Optional[str] = Field(None, example="Muammo: talabalar to'lovlarini kuzatish qiyin.")
    solution_statement: Optional[str] = Field(None, example="Yechim: yagona ilovada stipendiya va to'lovlarni boshqarish.")
    is_public: bool = Field(default=False, description="Maxfiylik sozlamasi (yangi paytda to'liq yopiq)")
    icon_name: Optional[str] = Field(default="rocket_launch", description="Startup ikonka nomi")


class FounderOnboardingResponse(BaseModel):
    message: str = "Startup muvaffaqiyatli yaratildi va AI tomonidan tahlil qilindi."
    project: ProjectResponse
    evaluation: ProjectEvaluationResponse
    roles: List[ProjectRoleResponse]
    top_matches: List[SpecialistMatchResult]


class SpecialistOnboardingRequest(BaseModel):
    # Step 1/3: O'zingiz haqida
    first_name: str = Field(..., example="Aziz")
    last_name: str = Field(..., example="Qosimov")
    title_role: str = Field(..., example="Frontend dasturchi")
    experience_level: str = Field(default="1-3 yil", example="1-3 yil", description="Tajribasiz, 1 yilgacha, 1-3 yil, 3-6 yil, 6 yildan ortiq")
    work_condition: str = Field(default="Masofaviy", example="Masofaviy", description="Masofaviy, Ofisda, Gibrid")
    
    # Step 2/3: Ko'nikmalar
    skills: List[str] = Field(default=[], example=["NextJS", "SQLite", "LLM", "No-code", "React"])
    bio: Optional[str] = None


class SpecialistOnboardingResponse(BaseModel):
    message: str = "Profilingiz muvaffaqiyatli yaratildi va AI tavsiyalar tayyorlandi."
    profile: SpecialistProfileResponse
    ai_recommendation_text: str
    matched_startups: List[ProjectRecommendationForSpecialist]


class OnboardingMetadataResponse(BaseModel):
    categories: List[str]
    audiences: List[str]
    stages: List[Dict[str, str]]
    experience_levels: List[str]
    work_conditions: List[str]
