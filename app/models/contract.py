import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class ContractStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PENDING = "PENDING"      # Kutilmoqda (Rad etish / Tasdiqlash)
    ACCEPTED = "ACCEPTED"    # Tasdiqlandi
    REJECTED = "REJECTED"    # Rad etildi
    CANCELLED = "CANCELLED"


class ContractPaymentType(str, enum.Enum):
    MONTHLY = "Oylik"
    EQUITY = "Loyihadan ulush"
    MIXED = "Aralash"


class DigitalContract(Base):
    """
    Raqamli Shartnoma (Startap — Shartnoma to'ldirish).
    Asoschi va nomzod o'rtasidagi rasmiy shartlar.
    """
    __tablename__ = "digital_contracts"

    id = Column(Integer, primary_key=True, index=True)
    contract_number = Column(String(50), default="#324123")  # Shartnoma raqami
    created_by_role = Column(String(50), default="SPECIALIST") # "SPECIALIST" yoki "FOUNDER"
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    founder_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    specialist_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # 1. Vazifa va ish tartibi
    role_title = Column(String(150), nullable=False)  # "Frontend dasturchi"
    responsibilities = Column(Text, nullable=False)   # "React va Next.js'da to'lov sahifalarini yaratish..."
    work_shape = Column(String(50), default="Masofaviy")  # Masofaviy, Ofisda, Gibrid
    weekly_hours = Column(Integer, default=20)        # 20 soat
    work_schedule = Column(String(100), default="Moslashuvchan")
    start_date = Column(String(50), default="01.11.2026")
    duration_months = Column(Integer, default=12)     # 12 oy
    
    # 2. To'lov shartlari
    payment_type = Column(Enum(ContractPaymentType), default=ContractPaymentType.MIXED)
    monthly_amount = Column(Float, default=3000000.0) # 3 000 000 so'm
    equity_percentage = Column(Float, default=12.0)   # 12%
    payment_method = Column(String(100), default="Bank orqali")
    monthly_pay_day = Column(Integer, default=5)      # Har oy 5-kuni
    equity_vesting = Column(String(255), default="12 oyda, har oy 1%")
    equity_explanation = Column(Text, default="12% — EduPay loyihasidagi egalik ulushi. Bu foydadan foiz emas. Ulush har oy yakunida rasmiylashtiriladi.")
    
    # 3. Shartnoma bandlari (Batafsil matnlar)
    clauses_deliverables = Column(Text, nullable=True)     # Vazifa va natijalar
    clauses_payment = Column(Text, nullable=True)          # To'lov va ulush
    clauses_confidentiality = Column(Text, nullable=True)  # Maxfiylik va mulkiy huquqlar
    
    additional_terms = Column(Text, nullable=True)
    status = Column(Enum(ContractStatus), default=ContractStatus.PENDING)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project")
    founder = relationship("User", foreign_keys=[founder_id])
    specialist = relationship("User", foreign_keys=[specialist_id])
