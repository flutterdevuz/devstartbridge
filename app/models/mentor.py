import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, JSON, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class SessionStatus(str, enum.Enum):
    PENDING = "PENDING"          # Kutilmoqda
    CONFIRMED = "CONFIRMED"      # Tasdiqlangan
    COMPLETED = "COMPLETED"      # Yakunlangan
    CANCELLED = "CANCELLED"      # Bekor qilingan


class EvaluationVerdict(str, enum.Enum):
    READY_FOR_INVESTMENT = "READY_FOR_INVESTMENT"      # Investitsiyaga tayyor
    NEEDS_MVP_REFINEMENT = "NEEDS_MVP_REFINEMENT"      # MVP takomillashtirish zarur
    PIVOT_RECOMMENDED = "PIVOT_RECOMMENDED"            # Yo'nalishni o'zgartirish (pivot)


class ActionItemStatus(str, enum.Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class MentorProfile(Base):
    __tablename__ = "mentor_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    title = Column(String(150), default="Startup Mentor & Tech Advisor")
    company = Column(String(150), nullable=True)
    experience_years = Column(Float, default=5.0)
    
    expertise = Column(JSON, default=list)  # ["FinTech", "EdTech", "AI", "Pitching", "B2B SaaS"]
    bio = Column(Text, nullable=True)
    
    hourly_rate = Column(Float, nullable=True, default=0.0)
    linkedin_url = Column(String(500), nullable=True)
    telegram_url = Column(String(100), nullable=True)
    calendar_url = Column(String(500), nullable=True)
    
    is_verified = Column(Boolean, default=True)
    rating = Column(Float, default=5.0)
    reviews_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="mentor_profile")


class MentorshipSession(Base):
    __tablename__ = "mentorship_sessions"

    id = Column(Integer, primary_key=True, index=True)
    mentor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    founder_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    
    topic = Column(String(255), nullable=False, default="Startap konsultatsiyasi")
    meeting_date = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer, default=45)
    meeting_link = Column(String(500), nullable=True)
    
    status = Column(Enum(SessionStatus), default=SessionStatus.PENDING)
    mentor_notes = Column(Text, nullable=True)
    founder_goals = Column(Text, nullable=True)
    
    rating = Column(Integer, nullable=True)
    feedback = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    mentor = relationship("User", foreign_keys=[mentor_id])
    founder = relationship("User", foreign_keys=[founder_id])
    project = relationship("Project")


class MentorActionItem(Base):
    __tablename__ = "mentor_action_items"

    id = Column(Integer, primary_key=True, index=True)
    mentor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(Integer, ForeignKey("mentorship_sessions.id", ondelete="SET NULL"), nullable=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=True)
    status = Column(Enum(ActionItemStatus), default=ActionItemStatus.TODO)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    mentor = relationship("User")
    project = relationship("Project")
    session = relationship("MentorshipSession")


class StartupEvaluation(Base):
    __tablename__ = "startup_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    mentor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    
    team_score = Column(Float, default=8.0)
    market_score = Column(Float, default=8.0)
    product_score = Column(Float, default=8.0)
    business_score = Column(Float, default=8.0)
    total_score = Column(Float, default=8.0)
    
    verdict = Column(Enum(EvaluationVerdict), default=EvaluationVerdict.NEEDS_MVP_REFINEMENT)
    strengths = Column(Text, nullable=True)
    weaknesses = Column(Text, nullable=True)
    recommendations = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    mentor = relationship("User")
    project = relationship("Project")
