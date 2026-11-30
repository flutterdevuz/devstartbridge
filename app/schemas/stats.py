from typing import List, Optional
from pydantic import BaseModel
from app.schemas.project import ProjectResponse
from app.schemas.user import SpecialistProfileResponse, UserResponse


class PlatformStatsResponse(BaseModel):
    total_projects: int
    active_startups: int
    total_specialists: int
    filled_roles_count: int
    average_match_score: float
    total_visits: int = 173
    total_partners: Optional[int] = 0
    ticker_roles: List[str]  # ["FRONTEND DASTURCHI", "GRAFIK DIZAYNER", "LLM MUTAXASSISI", "BACKEND DASTURCHI", "PRODUCT DIZAYNER"]


class SpecialistMatchResult(BaseModel):
    specialist_id: int
    user_id: int
    full_name: str
    title_role: str
    avatar_url: Optional[str] = None
    rating: float
    experience_years: float
    match_percentage: float   # Masalan 94.0%
    match_reasons: List[str]
    matched_role_id: Optional[int] = None
    matched_role_name: Optional[str] = None


class ProjectRecommendationForSpecialist(BaseModel):
    project_id: int
    title: str
    tagline: Optional[str] = None
    category: str
    stage: str
    overall_score: Optional[float] = None
    match_percentage: float
    match_reasons: List[str]
    role_needed: str
