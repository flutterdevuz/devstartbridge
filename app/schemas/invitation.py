from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from app.models.invitation import InvitationType, InvitationStatus


class InvitationBase(BaseModel):
    project_id: int
    project_role_id: Optional[int] = None
    recipient_id: int
    message: Optional[str] = None


class InvitationCreate(InvitationBase):
    type: InvitationType = InvitationType.FOUNDER_INVITATION


class InvitationStatusUpdate(BaseModel):
    status: InvitationStatus = Field(..., description="Yangi holat: ACCEPTED yoki REJECTED")


class InvitationResponse(BaseModel):
    id: int
    project_id: int
    project_role_id: Optional[int] = None
    sender_id: int
    recipient_id: int
    type: InvitationType
    status: InvitationStatus
    match_score: Optional[float] = None
    match_reasons: List[str] = []
    message: Optional[str] = None
    project_title: Optional[str] = None
    sender_name: Optional[str] = None
    recipient_name: Optional[str] = None
    role_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuickInviteRequest(BaseModel):
    """'TEZ TAKLIF': Bir tugma bilan butun jamoaga yoki top nomzodlarga taklif yuborish."""
    message: Optional[str] = "Bizning loyihamizga qo'shilishingizni taklif qilamiz!"


class QuickInviteResponse(BaseModel):
    project_id: int
    invitations_sent_count: int
    details: List[InvitationResponse]
