import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class ResourceCategory(str, enum.Enum):
    ALL = "Barchasi"
    DOCUMENT = "Hujjat"
    CODE = "Code"
    FIGMA = "Figma fayllar"


class ProjectResource(Base):
    """Startap loyihasi resurslari va fayllari ('Resurslar' bo'limi)."""
    __tablename__ = "project_resources"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    uploader_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    file_name = Column(String(255), nullable=False)   # "Portfolio.pdf", "image1.jpg", "ui-design.fig"
    category = Column(Enum(ResourceCategory), default=ResourceCategory.DOCUMENT)
    file_size_kb = Column(Float, default=282.7)
    file_url = Column(String(500), nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project")
    uploader = relationship("User")
