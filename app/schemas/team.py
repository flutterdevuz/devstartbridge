from typing import Optional
from pydantic import BaseModel, ConfigDict


class ShowcaseTeamMemberBase(BaseModel):
    full_name: str
    role_title: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    order: int = 0


class ShowcaseTeamMemberCreate(ShowcaseTeamMemberBase):
    pass


class ShowcaseTeamMemberResponse(ShowcaseTeamMemberBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProjectTeamMemberResponse(BaseModel):
    user_id: int
    full_name: str
    role_title: str
    avatar_url: Optional[str] = None
    is_founder: bool = False
    skills: list[str] = []

    model_config = ConfigDict(from_attributes=True)
