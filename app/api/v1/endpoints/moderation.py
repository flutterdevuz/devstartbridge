from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.moderation import UserReport, BlockedUser
from app.models.audit import AuditLog
from app.dependencies import get_current_user

router = APIRouter(prefix="/moderation", tags=["Moderatsiya, Shikoyat va Bloklash (UGC & Safety)"])


# --- Sxemalar ---

class CreateReportRequest(BaseModel):
    reported_user_id: Optional[int] = Field(None, example=2, description="Shikoyat qilinayotgan foydalanuvchi ID")
    project_id: Optional[int] = Field(None, example=1, description="Shikoyat qilinayotgan loyiha ID")
    reason: str = Field(..., example="spam", description="spam, harassment, inappropriate, scam, other")
    details: Optional[str] = Field(None, example="Ushbu foydalanuvchi qoidabuzarlik qilmoqda...")


class BlockUserRequest(BaseModel):
    blocked_id: int = Field(..., example=2, description="Bloklanayotgan foydalanuvchi ID")


class ReportResponse(BaseModel):
    id: int
    reporter_id: int
    reported_user_id: Optional[int]
    project_id: Optional[int]
    reason: str
    details: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# --- Endpoints ---

@router.post("/report", summary="Foydalanuvchi yoki kontent ustidan shikoyat qilish (Google Play UGC siyosati)")
def report_content(
    req: CreateReportRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not req.reported_user_id and not req.project_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shikoyat qilish uchun foydalanuvchi yoki loyiha ko'rsatilishi shart."
        )

    report = UserReport(
        reporter_id=current_user.id,
        reported_user_id=req.reported_user_id,
        project_id=req.project_id,
        reason=req.reason,
        details=req.details,
        status="PENDING"
    )
    db.add(report)

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        user_email=current_user.email or current_user.phone,
        action="CREATE_REPORT",
        entity_name="UserReport",
        details=f"Sabab: {req.reason}. Maqsad: user_{req.reported_user_id} / project_{req.project_id}",
        ip_address=request.client.host if request.client else None
    )
    db.add(audit)
    db.commit()

    return {
        "success": True,
        "message": "Shikoyatingiz qabul qilindi. 24 soat ichida ko'rib chiqiladi va chora ko'riladi.",
        "report_id": report.id
    }


@router.post("/block", summary="Foydalanuvchini bloklash (Google Play UGC)")
def block_user(
    req: BlockUserRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if req.blocked_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O'zingizni bloklay olmaysiz."
        )

    existing = db.query(BlockedUser).filter(
        BlockedUser.blocker_id == current_user.id,
        BlockedUser.blocked_id == req.blocked_id
    ).first()

    if existing:
        return {"success": True, "message": "Foydalanuvchi allaqachon bloklangan."}

    blocked = BlockedUser(blocker_id=current_user.id, blocked_id=req.blocked_id)
    db.add(blocked)

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        user_email=current_user.email or current_user.phone,
        action="BLOCK_USER",
        entity_name="User",
        entity_id=str(req.blocked_id),
        details=f"User {current_user.id} blocked user {req.blocked_id}",
        ip_address=request.client.host if request.client else None
    )
    db.add(audit)
    db.commit()

    return {"success": True, "message": "Foydalanuvchi muvaffaqiyatli bloklandi."}


@router.post("/unblock", summary="Foydalanuvchini blokdan chiqarish")
def unblock_user(
    req: BlockUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing = db.query(BlockedUser).filter(
        BlockedUser.blocker_id == current_user.id,
        BlockedUser.blocked_id == req.blocked_id
    ).first()

    if not existing:
        return {"success": True, "message": "Foydalanuvchi bloklanganlar ro'yxatida yo'q."}

    db.delete(existing)
    db.commit()
    return {"success": True, "message": "Foydalanuvchi blokdan chiqarildi."}


@router.get("/blocked", summary="Bloklangan foydalanuvchilar ro'yxati")
def get_blocked_users(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    blocked_list = db.query(BlockedUser).filter(BlockedUser.blocker_id == current_user.id).all()
    results = []
    for b in blocked_list:
        user = db.query(User).filter(User.id == b.blocked_id).first()
        if user:
            results.append({
                "id": user.id,
                "full_name": user.full_name,
                "phone": user.phone,
                "blocked_at": b.created_at
            })
    return {"blocked_users": results}


@router.get("/admin/reports", summary="[Admin] Shikoyatlar ro'yxati")
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not (current_user.is_superuser or (hasattr(current_user, 'role') and str(current_user.role).upper() in ['ADMIN', 'SUPER_ADMIN'])):
        raise HTTPException(status_code=403, detail="Faqat adminlar uchun ruxsat berilgan.")

    reports = db.query(UserReport).order_by(UserReport.created_at.desc()).all()
    return reports
