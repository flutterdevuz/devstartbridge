import enum
from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Text, JSON, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class InvitationType(str, enum.Enum):
    FOUNDER_INVITATION = "FOUNDER_INVITATION"        # Asoschidan mutaxassisga taklif
    SPECIALIST_APPLICATION = "SPECIALIST_APPLICATION"# Mutaxassisdan startapga ariza


class InvitationStatus(str, enum.Enum):
    PENDING = "PENDING"      # Kutilmoqda
    ACCEPTED = "ACCEPTED"    # Qabul qilindi
    REJECTED = "REJECTED"    # Rad etildi
    CANCELLED = "CANCELLED"  # Bekor qilindi


class Invitation(Base):
    """
    Tez taklif va arizalar tizimi (Moslik foizi bilan).
    """
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    project_role_id = Column(Integer, ForeignKey("project_roles.id", ondelete="CASCADE"), nullable=True)
    
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    recipient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    type = Column(Enum(InvitationType), nullable=False)
    status = Column(Enum(InvitationStatus), default=InvitationStatus.PENDING)
    
    match_score = Column(Float, nullable=True)     # Moslik foizi (masalan 92.5%)
    match_reasons = Column(JSON, default=list)    # Moslik asoslari
    message = Column(Text, nullable=True)          # Qo'shimcha xabar
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="invitations")
    project_role = relationship("ProjectRole", back_populates="invitations")
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_invitations")
    recipient = relationship("User", foreign_keys=[recipient_id], back_populates="received_invitations")
