import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, JSON, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class UserRole(str, enum.Enum):
    FOUNDER = "FOUNDER"          # Startup egasi: "Startup egasiman"
    SPECIALIST = "SPECIALIST"    # Mutaxassis: "Jamoa qidiryapman"
    MENTOR = "MENTOR"            # Mentor / Tracker / Maslahatchi
    MANAGER = "MANAGER"          # DevStartBridge Menejeri (Manager)
    DEVELOPER = "DEVELOPER"      # DevStartBridge Dasturchisi (Developer)
    ADMIN = "ADMIN"              # Administrator
    SUPER_ADMIN = "SUPER_ADMIN"  # Bosh Super Admin (to'liq nazorat)
    MODERATOR = "MODERATOR"      # Kontent va shikoyatlar moderatori
    OPERATOR = "OPERATOR"        # Qo'llab-quvvatlash operatori (faqat ko'rish)


class AvailabilityStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"          # Faol qidirmoqda
    BUSY = "BUSY"                    # Band
    OPEN_TO_OFFERS = "OPEN_TO_OFFERS"# Takliflarga ochiq


class WorkCondition(str, enum.Enum):
    REMOTE = "Masofaviy"
    OFFICE = "Ofisda"
    HYBRID = "Gibrid"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    # Telefon va email orqali kirish
    phone = Column(String(50), unique=True, index=True, nullable=True)
    email = Column(String(255), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=True)
    
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    full_name = Column(String(255), nullable=False, default="Foydalanuvchi")
    role = Column(Enum(UserRole), default=UserRole.FOUNDER, nullable=False)
    
    # Onboarding yakunlanganligi
    is_onboarded = Column(Boolean, default=False)
    language = Column(String(10), default="uz", nullable=False)
    
    telegram_handle = Column(String(100), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)
    daily_ai_queries_left = Column(Integer, default=5)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    
    # Pro Obuna (Startapper uchun)
    is_pro = Column(Boolean, default=False)
    pro_until = Column(DateTime, nullable=True)
    pro_plan = Column(String(50), nullable=True)

    # Firebase Cloud Messaging (FCM) Push Token
    fcm_token = Column(String(500), nullable=True, index=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    specialist_profile = relationship("SpecialistProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    mentor_profile = relationship("MentorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="founder", cascade="all, delete-orphan")
    sent_invitations = relationship("Invitation", foreign_keys="Invitation.sender_id", back_populates="sender", cascade="all, delete-orphan")
    received_invitations = relationship("Invitation", foreign_keys="Invitation.recipient_id", back_populates="recipient", cascade="all, delete-orphan")


class SpecialistProfile(Base):
    __tablename__ = "specialist_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Kasbi: "Frontend dasturchi", "Backend dasturchi", "UX/UI dizayner", "Product designer"
    title_role = Column(String(150), index=True, nullable=False)
    
    # Tajriba: "Tajribasiz", "1 yilgacha", "1-3 yil", "3-6 yil", "6 yildan ortiq"
    experience_level = Column(String(50), default="1-3 yil")
    experience_years = Column(Float, default=2.0)
    
    # Ish sharoiti: "Masofaviy", "Ofisda", "Gibrid"
    work_condition = Column(String(50), default="Masofaviy")
    
    # Ko'nikmalar: ["NextJS", "SQLite", "LLM", "No-code", "React", "Figma"]
    skills = Column(JSON, default=list)
    
    bio = Column(Text, nullable=True)
    portfolio_url = Column(String(500), nullable=True)
    github_url = Column(String(500), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    
    # Rezyume (PDF yuklab olish)
    cv_url = Column(String(500), default="/downloads/Aziz_Eshmatov_CV.pdf")
    cv_filename = Column(String(255), default="Aziz_Eshmatov_CV.pdf")
    
    hourly_rate = Column(Float, nullable=True)
    equity_preference = Column(Boolean, default=True)
    availability_status = Column(Enum(AvailabilityStatus), default=AvailabilityStatus.AVAILABLE)
    rating = Column(Float, default=5.0)
    completed_projects_count = Column(Integer, default=0)

    # Relationships
    user = relationship("User", back_populates="specialist_profile")
