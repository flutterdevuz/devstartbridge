from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.invitation import Invitation, InvitationStatus, InvitationType
from app.models.project import ProjectRole, RoleStatus


def get_invitation_by_id(db: Session, invitation_id: int) -> Optional[Invitation]:
    return db.query(Invitation).filter(Invitation.id == invitation_id).first()


def get_user_invitations(db: Session, user_id: int) -> List[Invitation]:
    return db.query(Invitation).filter(
        (Invitation.recipient_id == user_id) | (Invitation.sender_id == user_id)
    ).order_by(Invitation.created_at.desc()).all()


def update_invitation_status(
    db: Session,
    invitation: Invitation,
    new_status: InvitationStatus
) -> Invitation:
    invitation.status = new_status
    
    # Agar taklif qabul qilingan bo'lsa va tegishli rol bo'lsa, rolni FILLED holatiga o'tkazish
    if new_status == InvitationStatus.ACCEPTED and invitation.project_role_id:
        role = db.query(ProjectRole).filter(ProjectRole.id == invitation.project_role_id).first()
        if role:
            role.status = RoleStatus.FILLED
            # Agar founder mutaxassisni taklif qilgan bo'lsa recipient specialist
            if invitation.type == InvitationType.FOUNDER_INVITATION:
                role.assigned_specialist_id = invitation.recipient_id
            else:
                role.assigned_specialist_id = invitation.sender_id
                
    db.commit()
    db.refresh(invitation)
    return invitation
