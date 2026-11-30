import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, JSON, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class ProjectStage(str, enum.Enum):
    IDEA = "IDEA"            # G'oya
    MVP = "MVP"              # MVP davri
    PROTOTYPE = "PROTOTYPE"  # Prototip
    GROWTH = "GROWTH"        # O'sish / Masshtab


class ProjectStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    ANALYZING = "ANALYZING"
    ACTIVE = "ACTIVE"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


class RolePriority(str, enum.Enum):
    HIGH = "HIGH"      # Yuqori
    MEDIUM = "MEDIUM"  # O'rta
    LOW = "LOW"        # Quyi


class RoleStatus(str, enum.Enum):
    VACANT = "VACANT"    # Ochiq / Bo'sh
    INVITED = "INVITED"  # Nomzodga taklif yuborilgan
    FILLED = "FILLED"    # Jamoa a'zosi topilgan va tasdiqlangan


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    founder_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Startup ma'lumotlari
    title = Column(String(255), index=True, nullable=False)        # Nomi: EduPay, FinTravel
    tagline = Column(String(500), nullable=True)                  # Qisqa shior
    description = Column(Text, nullable=False)                    # Tavsifi
    
    # Yangi: Muammo va Yechim tushuntirishi (Vakansiya sahifasida ko'rinadi)
    problem_statement = Column(Text, nullable=True)               # Muammo: talabalar to'lovlarini kuzatish qiyin...
    solution_statement = Column(Text, nullable=True)              # Yechim: yagona ilovada stipendiya, turar joy...
    
    category = Column(String(100), index=True, nullable=False)    # Asosiy kategoriya (EdTech, FinTech, AI, SaaS)
    categories_list = Column(JSON, default=list)                  # ["SaaS", "HealthTech", "E-commerce"]
    
    target_audience = Column(String(255), nullable=False)         # Maqsadli auditoriya (Talabalar)
    audiences_list = Column(JSON, default=list)                   # ["Talabalar", "OTM'lar"]
    stage = Column(Enum(ProjectStage), default=ProjectStage.IDEA) # Bosqich (G'oya, MVP, Prototip, O'sish)
    
    status = Column(Enum(ProjectStatus), default=ProjectStatus.ACTIVE)
    is_public = Column(Boolean, default=False)                    # Maxfiylik sozlamasi: yangi paytda to'liq yopiq (False)
    icon_name = Column(String(500), default="rocket_launch", nullable=True) # Startup ikonka yoki rasm yo'li
    mvp_duration_weeks = Column(Integer, default=4)               # MVP davri (haftalar soni)
    views_count = Column(Integer, default=0)                      # Tashriflar / ko'rishlar soni
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    founder = relationship("User", back_populates="projects")
    evaluation = relationship("ProjectEvaluation", back_populates="project", uselist=False, cascade="all, delete-orphan")
    roles = relationship("ProjectRole", back_populates="project", cascade="all, delete-orphan")
    invitations = relationship("Invitation", back_populates="project", cascade="all, delete-orphan")


class ProjectRole(Base):
    """Rol-xarita va Vakansiyalar (Jamoa kerak bo'lgan o'rinlar)."""
    __tablename__ = "project_roles"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    
    role_name = Column(String(150), nullable=False)  # "Frontend dasturchi", "Backend dasturchi", "UX/UI dizayner"
    priority = Column(Enum(RolePriority), default=RolePriority.HIGH)
    experience_required = Column(String(50), default="1-3 yil")  # "Tajriba 1-3 yil"
    required_skills = Column(JSON, default=list)     # ["React", "NextJS"]
    description = Column(Text, nullable=True)
    status = Column(Enum(RoleStatus), default=RoleStatus.VACANT)
    assigned_specialist_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="roles")
    assigned_specialist = relationship("User", foreign_keys=[assigned_specialist_id])
    invitations = relationship("Invitation", back_populates="project_role")
