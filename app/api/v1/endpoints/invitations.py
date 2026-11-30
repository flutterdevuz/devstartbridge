from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, SpecialistProfile
from app.models.project import Project, ProjectRole, RoleStatus
from app.models.invitation import Invitation, InvitationStatus, InvitationType
from app.models.notification import Notification
from app.schemas.invitation import (
    InvitationCreate, InvitationStatusUpdate, InvitationResponse,
    QuickInviteRequest, QuickInviteResponse
)
from app.crud.crud_invitation import (
    get_invitation_by_id, get_user_invitations, update_invitation_status
)
from app.crud.crud_project import get_project_by_id
from app.services.matching_engine import MatchingEngineService
from app.dependencies import get_current_user, get_current_active_founder

router = APIRouter(prefix="/invitations", tags=["Takliflar va Matchmaking (Invitations)"])


@router.post(
    "",
    response_model=InvitationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yakka tartibda taklif yuborish yoki loyihaga ariza topshirish"
)
def create_invitation(
    invitation_in: InvitationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = get_project_by_id(db, project_id=invitation_in.project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")

    recipient = db.query(User).filter(User.id == invitation_in.recipient_id).first()
    if not recipient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Qabul qiluvchi foydalanuvchi topilmadi.")

    # Moslik foizini hisoblash
    match_score = 75.0
    match_reasons = ["Loyiha yo'nalishiga mos keladi"]
    
    if invitation_in.project_role_id:
        role = db.query(ProjectRole).filter(ProjectRole.id == invitation_in.project_role_id).first()
        spec_user_id = invitation_in.recipient_id if invitation_in.type == InvitationType.FOUNDER_INVITATION else current_user.id
        spec_profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == spec_user_id).first()
        
        if role and spec_profile:
            calc = MatchingEngineService.calculate_match(
                role_name=role.role_name,
                required_skills=role.required_skills or [],
                specialist_title=spec_profile.title_role,
                specialist_skills=spec_profile.skills or [],
                experience_years=spec_profile.experience_years,
                availability=spec_profile.availability_status
            )
            match_score = calc["match_percentage"]
            match_reasons = calc["reasons"]

    # Dublikat tekshiruvi: faol ariza yoki taklif mavjud bo'lsa qayta yuborilmasin
    existing_inv = db.query(Invitation).filter(
        Invitation.project_id == invitation_in.project_id,
        Invitation.project_role_id == invitation_in.project_role_id,
        Invitation.sender_id == current_user.id,
        Invitation.recipient_id == invitation_in.recipient_id,
        Invitation.status.in_([InvitationStatus.PENDING, InvitationStatus.ACCEPTED])
    ).first()
    if existing_inv:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ushbu nomzod/vakansiyaga allaqachon ariza yoki taklif yuborilgan."
        )

    invitation = Invitation(
        project_id=invitation_in.project_id,
        project_role_id=invitation_in.project_role_id,
        sender_id=current_user.id,
        recipient_id=invitation_in.recipient_id,
        type=invitation_in.type,
        status=InvitationStatus.PENDING,
        match_score=match_score,
        match_reasons=match_reasons,
        message=invitation_in.message
    )
    db.add(invitation)

    # Qabul qiluvchiga real bildirishnoma yaratish
    notif_title = (
        f"{current_user.full_name} sizga hamkorlik taklifi yubordi!"
        if invitation_in.type == InvitationType.FOUNDER_INVITATION
        else f"{current_user.full_name} yangi ariza yubordi!"
    )
    notif = Notification(
        user_id=invitation_in.recipient_id,
        title=notif_title,
        subtitle=project.title,
        message=invitation_in.message or f"{project.title} loyihasi bo'yicha taklif.",
        is_read=False,
        has_action=True,
        action_url=f"/invitations/{invitation.id}"
    )
    db.add(notif)

    db.commit()
    db.refresh(invitation)
    return invitation


@router.post(
    "/projects/{project_id}/quick-invite",
    response_model=QuickInviteResponse,
    summary="TEZ TAKLIF: Bir tugma bilan butun jamoaga / top nomzodlarga taklif yuborish"
)
def quick_invite_full_team(
    project_id: int,
    request: QuickInviteRequest,
    current_user: User = Depends(get_current_active_founder),
    db: Session = Depends(get_db)
):
    """
    **TEZ TAKLIF xususiyati:**
    Bir tugma bilan loyihaning barcha bo'sh o'rinlari ('Rol-xarita') uchun tizimdagi
    eng yuqori moslik foiziga ega nomzodlarga avtomatik taklif yuboriladi.
    """
    created_invites = MatchingEngineService.quick_invite_team(
        db=db,
        founder_user_id=current_user.id,
        project_id=project_id,
        message=request.message
    )
    
    return QuickInviteResponse(
        project_id=project_id,
        invitations_sent_count=len(created_invites),
        details=[InvitationResponse.model_validate(inv) for inv in created_invites]
    )


@router.get("", response_model=List[InvitationResponse], summary="Mening barcha takliflarim va arizalarim")
def list_my_invitations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    invitations = get_user_invitations(db, user_id=current_user.id)
    results = []
    for inv in invitations:
        resp = InvitationResponse.model_validate(inv)
        if inv.project:
            resp.project_title = inv.project.title
        if inv.sender:
            resp.sender_name = inv.sender.full_name
        if inv.recipient:
            resp.recipient_name = inv.recipient.full_name
        if inv.project_role:
            resp.role_name = inv.project_role.role_name
        results.append(resp)
    return results


@router.patch("/{invitation_id}/status", response_model=InvitationResponse, summary="Taklif holatini o'zgartirish (Qabul qilish / Rad etish)")
def change_invitation_status(
    invitation_id: int,
    status_in: InvitationStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    invitation = get_invitation_by_id(db, invitation_id=invitation_id)
    if not invitation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Taklif topilmadi.")

    # Faqat qabul qiluvchi o'zgartira oladi
    if invitation.recipient_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Faqat taklif yuborilgan shaxs holatni o'zgartira oladi."
        )

    updated = update_invitation_status(db, invitation=invitation, new_status=status_in.status)

    # Arizachiga/taklif yuboruvchiga natija bo'yicha bildirishnoma yuborish
    is_accepted = status_in.status == InvitationStatus.ACCEPTED
    notif_title = (
        f"{current_user.full_name} arizangizni qabul qildi!"
        if is_accepted
        else f"{current_user.full_name} arizangizni rad etdi."
    )
    notif_msg = (
        "Tabriklaymiz! Loyiha asoschisi arizangizni ma'qulladi. Endi chat orqali muloqot qilishingiz mumkin."
        if is_accepted
        else "Arizangiz ko'rib chiqildi, biroq hozirda boshqa nomzod tanlandi."
    )
    status_notif = Notification(
        user_id=invitation.sender_id,
        title=notif_title,
        subtitle=invitation.project.title if invitation.project else None,
        message=notif_msg,
        is_read=False,
        has_action=True,
        action_url=f"/projects/{invitation.project_id}" if invitation.project_id else None
    )
    db.add(status_notif)
    db.commit()

    return updated
