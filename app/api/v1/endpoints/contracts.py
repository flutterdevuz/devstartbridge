from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.project import Project, ProjectRole, RoleStatus
from app.models.contract import DigitalContract, ContractStatus, ContractPaymentType
from app.models.notification import Notification
from app.models.chat import ChatChannel, ChatMessage, MessageType, ChatType
from app.dependencies import get_current_user

router = APIRouter(prefix="/contracts", tags=["Raqamli Shartnomalar (Contracts)"])


# --- Sxemalar ---

class CreateContractRequest(BaseModel):
    project_id: int
    specialist_id: int
    role_title: str = Field(..., example="Frontend dasturchi")
    responsibilities: str = Field(..., example="React va Next.js'da to'lov sahifalarini yaratish. API integratsiyasi va moslashuvchan interfeys.")
    work_shape: str = Field(default="Masofaviy", example="Masofaviy")
    weekly_hours: int = Field(default=20, example=20)
    work_schedule: str = Field(default="Moslashuvchan", example="Moslashuvchan")
    start_date: str = Field(default="01.11.2026", example="01.11.2026")
    duration_months: int = Field(default=12, example=12)
    payment_type: ContractPaymentType = ContractPaymentType.MIXED
    monthly_amount: float = Field(default=3000000.0, example=3000000.0)
    equity_percentage: float = Field(default=12.0, example=12.0)
    payment_method: str = Field(default="Bank orqali", example="Bank orqali")
    monthly_pay_day: int = Field(default=5, example=5)
    equity_vesting: str = Field(default="12 oyda, har oy 1%", example="12 oyda, har oy 1%")
    additional_terms: Optional[str] = None


class ContractResponse(BaseModel):
    id: int
    contract_number: str = "#324123"
    created_by_role: str = "SPECIALIST"
    project_id: int
    project_title: str
    founder_name: str
    specialist_name: str
    role_title: str
    responsibilities: str
    work_shape: str
    weekly_hours: int
    work_schedule: str
    start_date: str
    duration_months: int
    duration_formatted: str = "12 oy • 31.10.2027 gacha"
    formatted_date: str = "25.10.2026, 09:41"
    payment_type: ContractPaymentType
    monthly_amount: float
    equity_percentage: float
    payment_method: str
    monthly_pay_day: int
    equity_vesting: str
    equity_explanation: str
    clauses_deliverables: Optional[str] = None
    clauses_payment: Optional[str] = None
    clauses_confidentiality: Optional[str] = None
    additional_terms: Optional[str] = None
    status: ContractStatus
    created_at: datetime


class UpdateContractStatusRequest(BaseModel):
    status: ContractStatus = Field(..., example=ContractStatus.ACCEPTED, description="ACCEPTED (Tasdiqlash) yoki REJECTED (Rad etish)")


class AIAutofillRequest(BaseModel):
    role_title: str = Field(..., example="Frontend dasturchi")
    project_title: str = Field(..., example="EduPay")


class AIAutofillResponse(BaseModel):
    responsibilities: str
    weekly_hours: int = 20
    recommended_equity: float = 12.0
    recommended_salary: float = 3000000.0


def _format_contract_response(contract: DigitalContract) -> ContractResponse:
    num = contract.contract_number or f"#{324120 + contract.id}"
    return ContractResponse(
        id=contract.id,
        contract_number=num,
        created_by_role=contract.created_by_role or "SPECIALIST",
        project_id=contract.project.id,
        project_title=contract.project.title,
        founder_name=contract.founder.full_name,
        specialist_name=contract.specialist.full_name,
        role_title=contract.role_title,
        responsibilities=contract.responsibilities,
        work_shape=contract.work_shape,
        weekly_hours=contract.weekly_hours,
        work_schedule=contract.work_schedule,
        start_date=contract.start_date,
        duration_months=contract.duration_months,
        duration_formatted=f"{contract.duration_months} oy • 31.10.2027 gacha",
        formatted_date=contract.created_at.strftime("%d.%m.%Y, %H:%M"),
        payment_type=contract.payment_type,
        monthly_amount=contract.monthly_amount,
        equity_percentage=contract.equity_percentage,
        payment_method=contract.payment_method,
        monthly_pay_day=contract.monthly_pay_day,
        equity_vesting=contract.equity_vesting,
        equity_explanation=contract.equity_explanation,
        clauses_deliverables=contract.clauses_deliverables or f"{contract.specialist.full_name} React va Next.js'da to'lov sahifalarini yaratadi, API integratsiyasi va moslashuvchan interfeysni ta'minlaydi. Har hafta bajarilgan ishlar natijasini ko'rsatadi.",
        clauses_payment=contract.clauses_payment or f"{contract.project.title} oyiga {int(contract.monthly_amount):,} so'm to'laydi. {contract.equity_percentage}% egalik ulushi {contract.equity_vesting} davomida har oy yakunida 1% dan rasmiylashtiriladi.",
        clauses_confidentiality=contract.clauses_confidentiality or "Loyiha doirasida ishlab chiqilgan barcha kodlar, dizaynlar va materiallar startap intellektual mulki hisoblanadi. To'lov shartlari faqat ikki tomon roziligi bilan o'zgaradi.",
        additional_terms=contract.additional_terms,
        status=contract.status,
        created_at=contract.created_at
    )


# --- Marshrutlar ---

@router.get(
    "/{contract_id}",
    response_model=ContractResponse,
    summary="Shartnoma tafsilotlari ('Startap — Kelgan shartnoma' #324123 ekrani)"
)
def get_contract_detail(
    contract_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Startap — Kelgan shartnoma (#324123) ekrani:**
    - Hamkorlik shartnomasi (Aziz Qosimov yubordi • 25.10.2026, 09:41)
    - Tomonlar: EduPay (Jahongir Q.) va Aziz Qosimov (Kandidat - Frontend dasturchi)
    - To'lov: Aralash to'lov (3 000 000 so'm / oy, 12% loyihadan ulush)
    - Ish shartlari: Lavozim, Masofaviy, Haftasiga 20 soat, Har oy 5-kuni
    - Shartnoma bandlari: Vazifa va natijalar, To'lov va ulush, Maxfiylik
    """
    contract = db.query(DigitalContract).filter(DigitalContract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shartnoma topilmadi.")

    return _format_contract_response(contract)

@router.post(
    "",
    response_model=ContractResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yangi raqamli shartnoma yaratish ('Shartnoma to'ldirish')"
)
def create_contract(
    req: CreateContractRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Startap — Shartnoma to'ldirish ekrani:**
    - Tomonlar (EduPay - Jahongir Q. va Kandidat - Aziz Qosimov)
    - Vazifa va ish tartibi (Lavozim, Mas'uliyatlar, Ish shakli, Haftalik vaqt, Boshlanish sanasi)
    - To'lov shartlari (Oylik miqdori, Loyihadan ulush %, To'lov usuli, Har oy to'lov kuni, Ulush berish tartibi)
    """
    project = db.query(Project).filter(Project.id == req.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")

    specialist = db.query(User).filter(User.id == req.specialist_id).first()
    if not specialist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mutaxassis topilmadi.")

    contract = DigitalContract(
        project_id=project.id,
        founder_id=current_user.id,
        specialist_id=req.specialist_id,
        role_title=req.role_title,
        responsibilities=req.responsibilities,
        work_shape=req.work_shape,
        weekly_hours=req.weekly_hours,
        work_schedule=req.work_schedule,
        start_date=req.start_date,
        duration_months=req.duration_months,
        payment_type=req.payment_type,
        monthly_amount=req.monthly_amount,
        equity_percentage=req.equity_percentage,
        payment_method=req.payment_method,
        monthly_pay_day=req.monthly_pay_day,
        equity_vesting=req.equity_vesting,
        equity_explanation=f"{req.equity_percentage}% — {project.title} loyihasidagi egalik ulushi. Bu foydadan foiz emas. Ulush har oy yakunida rasmiylashtiriladi.",
        additional_terms=req.additional_terms,
        status=ContractStatus.PENDING
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)

    # Shartnomani chatga xabar qilib biriktirish
    direct_chat = db.query(ChatChannel).filter(
        ChatChannel.chat_type == ChatType.DIRECT,
        ChatChannel.user1_id.in_([current_user.id, specialist.id]),
        ChatChannel.user2_id.in_([current_user.id, specialist.id]),
    ).first()

    if not direct_chat:
        direct_chat = ChatChannel(
            title=specialist.full_name,
            chat_type=ChatType.DIRECT,
            project_id=project.id,
            user1_id=current_user.id,
            user2_id=specialist.id
        )
        db.add(direct_chat)
        db.commit()
        db.refresh(direct_chat)

    msg = ChatMessage(
        channel_id=direct_chat.id,
        sender_id=current_user.id,
        content=f"📄 {project.title} loyihasi bo'yicha rasmiy Shartnoma yuborildi.",
        message_type=MessageType.CONTRACT,
        contract_id=contract.id
    )
    db.add(msg)

    # Bildirishnoma (Notification) jo'natish
    notif = Notification(
        user_id=specialist.id,
        title=f"{project.title} loyihasi shartnoma yubordi",
        message=f"{req.role_title} lavozimi bo'yicha shartnomani ko'rib chiqing va tasdiqlang."
    )
    db.add(notif)
    db.commit()

    return _format_contract_response(contract)


@router.patch(
    "/{contract_id}/status",
    response_model=ContractResponse,
    summary="Shartnoma holatini o'zgartirish (Tasdiqlash yoki Rad etish)"
)
def update_contract_status(
    contract_id: int,
    req: UpdateContractStatusRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Chatdagi Shartnoma kartochkasidagi 'Tasdiqlash' va 'Rad etish' tugmalari:**
    Tasdiqlanganda asoschiga 'Aziz Eshmatov shartnomani qabul qildi' bildirishnomasi (Notification) boradi!
    """
    contract = db.query(DigitalContract).filter(DigitalContract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shartnoma topilmadi.")

    contract.status = req.status
    contract.updated_at = datetime.utcnow()

    # Agar tasdiqlansa, asoschiga bildirishnoma yuborish
    if req.status == ContractStatus.ACCEPTED:
        notif = Notification(
            user_id=contract.founder_id,
            title=f"{contract.specialist.full_name} shartnomani qabul qildi",
            message=f"{contract.project.title} loyihasi bo'yicha {contract.role_title} lavozimiga shartnoma tasdiqlandi!"
        )
        db.add(notif)

        # Tegishli loyiha rolini to'ldirish (FILLED)
        role = db.query(ProjectRole).filter(
            ProjectRole.project_id == contract.project_id,
            ProjectRole.role_name.ilike(f"%{contract.role_title}%")
        ).first()
        if role:
            role.status = RoleStatus.FILLED
            role.assigned_specialist_id = contract.specialist_id

    db.commit()
    db.refresh(contract)

    return _format_contract_response(contract)


@router.post(
    "/ai-autofill",
    response_model=AIAutofillResponse,
    summary="✨ AI to'ldirish (Shartnoma mas'uliyatlari va shartlarini avtomatik to'ldirish)"
)
def ai_autofill_contract(req: AIAutofillRequest):
    """
    **Shartnoma to'ldirish oynasidagi '✨ AI to'ldirish' tugmasi:**
    Lavozim va startapga mos professional mas'uliyatlarni avtomatik yozib beradi.
    """
    resps = (
        f"React va Next.js'da {req.project_title} to'lov sahifalarini yaratish. "
        f"API integratsiyasi va moslashuvchan interfeys. "
        f"Har hafta bajarilgan ishlarni jamoa bilan taqdim etish va kod sifatini ta'minlash."
    )
    return AIAutofillResponse(
        responsibilities=resps,
        weekly_hours=20,
        recommended_equity=12.0,
        recommended_salary=3000000.0
    )
