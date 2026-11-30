from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict
from app.models.user import UserRole, AvailabilityStatus


class SpecialistProfileBase(BaseModel):
    title_role: str
    experience_level: str = "1-3 yil"
    experience_years: float = 2.0
    work_condition: str = "Masofaviy"
    skills: List[str] = []
    bio: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    cv_url: Optional[str] = "/downloads/Aziz_Eshmatov_CV.pdf"
    cv_filename: Optional[str] = "Aziz_Eshmatov_CV.pdf"
    hourly_rate: Optional[float] = None
    equity_preference: bool = True
    availability_status: AvailabilityStatus = AvailabilityStatus.AVAILABLE


class SpecialistProfileCreate(SpecialistProfileBase):
    pass


class SpecialistProfileUpdate(BaseModel):
    title_role: Optional[str] = None
    experience_level: Optional[str] = None
    experience_years: Optional[float] = None
    work_condition: Optional[str] = None
    skills: Optional[List[str]] = None
    bio: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    cv_url: Optional[str] = None
    cv_filename: Optional[str] = None
    hourly_rate: Optional[float] = None
    equity_preference: Optional[bool] = None
    availability_status: Optional[AvailabilityStatus] = None


class SpecialistProfileResponse(SpecialistProfileBase):
    id: int
    user_id: int
    rating: float
    completed_projects_count: int
    full_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class UserBase(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: str
    role: UserRole = UserRole.FOUNDER
    telegram_handle: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None


class UserCreate(UserBase):
    password: Optional[str] = None
    specialist_profile: Optional[SpecialistProfileCreate] = None


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    telegram_handle: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_onboarded: bool
    is_superuser: bool
    created_at: datetime
    specialist_profile: Optional[SpecialistProfileResponse] = None

    model_config = ConfigDict(from_attributes=True)
