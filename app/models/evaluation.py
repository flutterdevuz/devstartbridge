from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Text, JSON, Boolean, String
from sqlalchemy.orm import relationship
from app.database import Base


class ProjectEvaluation(Base):
    """
    AI Loyiha Bahosi: 4 mezon bo'yicha 10 ballik baholash, global va mahalliy raqobatchilar
    tahlili hamda bozorda g'alaba qozonish uchun strategik o'zgartirishlar (Pivot) xulosasi.
    """
    __tablename__ = "project_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)

    # 4 ta asosiy mezon (10 ballik tizim)
    idea_uniqueness = Column(Float, nullable=False)       # G'oya unikalligi (masalan 8.0/10)
    problem_relevance = Column(Float, nullable=False)     # Muammo dolzarbligi (masalan 8.0/10)
    market_demand = Column(Float, nullable=False)         # Bozordagi ehtiyoj (masalan 3.0/10)
    technical_feasibility = Column(Float, nullable=False) # Texnik imkoniyatlar (masalan 7.0/10)
    
    # O'rtacha / yakuniy ball (1-10)
    overall_score = Column(Float, nullable=False)

    # AI tahlil xulosalari
    summary_text = Column(Text, nullable=False)           # Umumiy xulosa matni
    strengths = Column(JSON, default=list)               # Kuchli tomonlar
    weaknesses = Column(JSON, default=list)              # Zaif joylar va risklar
    recommendations = Column(JSON, default=list)         # Taklif va tavsiyalar

    # Dunyo va mintaqaviy raqobatchilar tahlili (Global & Regional Market Analysis)
    has_global_counterparts = Column(Boolean, default=False)             # Dunyoda bunday analoglar bormi?
    market_saturation = Column(String(100), default="O'rtacha raqobat")  # Bozor to'yinganligi darajasi
    competitors = Column(JSON, default=list)                             # O'xshash analoglar ro'yxati
    pivot_recommendations = Column(JSON, default=list)                   # Analoglardan ajralib turish uchun o'zgartirishlar
    uniqueness_advice = Column(Text, nullable=True)                      # Noyoblik va yondashuv bo'yicha AI tavsiyasi

    evaluated_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="evaluation")
