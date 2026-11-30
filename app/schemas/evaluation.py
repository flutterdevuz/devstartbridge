from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class ProjectEvaluationBase(BaseModel):
    idea_uniqueness: float = Field(..., ge=1.0, le=10.0, description="G'oya unikalligi (1-10 ball)")
    problem_relevance: float = Field(..., ge=1.0, le=10.0, description="Muammo dolzarbligi (1-10 ball)")
    market_demand: float = Field(..., ge=1.0, le=10.0, description="Bozordagi ehtiyoj (1-10 ball)")
    technical_feasibility: float = Field(..., ge=1.0, le=10.0, description="Texnik imkoniyatlar (1-10 ball)")
    overall_score: float = Field(..., ge=1.0, le=10.0, description="Umumiy o'rtacha ball (1-10 ball)")
    summary_text: str
    strengths: List[str] = []
    weaknesses: List[str] = []
    recommendations: List[str] = []

    # Dunyo va mahalliy raqobatchilar tahlili hamda o'zgartirishlar (Pivot)
    has_global_counterparts: bool = False
    market_saturation: Optional[str] = "O'rtacha raqobat"
    competitors: List[Dict[str, Any]] = []
    pivot_recommendations: List[Dict[str, Any]] = []
    uniqueness_advice: Optional[str] = None


class ProjectEvaluationCreate(ProjectEvaluationBase):
    pass


class ProjectEvaluationResponse(ProjectEvaluationBase):
    id: int
    project_id: int
    evaluated_at: datetime

    model_config = ConfigDict(from_attributes=True)
