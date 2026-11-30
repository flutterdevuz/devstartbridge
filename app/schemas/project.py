from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from app.models.project import ProjectStage, ProjectStatus, RolePriority, RoleStatus
from app.schemas.evaluation import ProjectEvaluationResponse
from app.schemas.team import ProjectTeamMemberResponse


class ProjectRoleBase(BaseModel):
    role_name: str = Field(..., description="Masalan: 'Frontend dasturchi', 'Backend dasturchi', 'UX/UI dizayner'")
    priority: RolePriority = RolePriority.HIGH
    experience_required: str = Field(default="1-3 yil", example="Tajriba 1-3 yil")
    required_skills: List[str] = []
    description: Optional[str] = None


class ProjectRoleCreate(ProjectRoleBase):
    pass


class ProjectRoleResponse(ProjectRoleBase):
    id: int
    project_id: int
    status: RoleStatus
    assigned_specialist_id: Optional[int] = None
    created_at: datetime
    project_title: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ProjectBase(BaseModel):
    title: str = Field(..., description="Loyiha nomi: EduPay, FinTravel")
    tagline: Optional[str] = Field(None, description="Qisqa shior")
    description: str = Field(..., description="Loyiha tavsifi")
    problem_statement: Optional[str] = Field(None, description="Muammo bayoni")
    solution_statement: Optional[str] = Field(None, description="Yechim bayoni")
    category: str = Field(..., description="Kategoriya (EdTech, FinTech, AI, SaaS)")
    categories_list: List[str] = Field(default=[], description="Tanlangan kategoriyalar")
    target_audience: str = Field(..., description="Maqsadli auditoriya (Talabalar)")
    audiences_list: List[str] = Field(default=[], description="Tanlangan auditoriyalar")
    stage: ProjectStage = Field(ProjectStage.IDEA, description="Bosqich (G'oya, MVP, Prototip, O'sish)")
    is_public: bool = Field(False, description="Maxfiylik sozlamasi: yangi loyiha to'liq yopiq bo'ladi")
    icon_name: Optional[str] = Field("rocket_launch", description="Startup ikonka nomi (masalan: rocket_launch, lightbulb, school, payments, smart_toy...)")
    mvp_duration_weeks: int = Field(4, description="MVP davri (haftalarda)")


class ProjectCreate(ProjectBase):
    initial_roles: Optional[List[ProjectRoleCreate]] = None


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    tagline: Optional[str] = None
    description: Optional[str] = None
    problem_statement: Optional[str] = None
    solution_statement: Optional[str] = None
    category: Optional[str] = None
    categories_list: Optional[List[str]] = None
    target_audience: Optional[str] = None
    audiences_list: Optional[List[str]] = None
    stage: Optional[ProjectStage] = None
    status: Optional[ProjectStatus] = None
    is_public: Optional[bool] = None
    icon_name: Optional[str] = None
    mvp_duration_weeks: Optional[int] = None


class ProjectResponse(ProjectBase):
    id: int
    founder_id: int
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectWithDetailsResponse(ProjectResponse):
    evaluation: Optional[ProjectEvaluationResponse] = None
    roles: List[ProjectRoleResponse] = []
    team_members: List[ProjectTeamMemberResponse] = []

    model_config = ConfigDict(from_attributes=True)
