from datetime import datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field


class SlideStat(BaseModel):
    value: str
    label: str


class SlideChart(BaseModel):
    type: str = "bar"  # bar, line, pie
    labels: List[str] = []
    values: List[float] = []


class PitchDeckSlide(BaseModel):
    id: str
    layout: str
    title: str
    subtitle: Optional[str] = None
    bullets: Optional[List[str]] = []
    stats: Optional[List[SlideStat]] = []
    chart: Optional[SlideChart] = None
    image_prompt: Optional[str] = None
    image_url: Optional[str] = None
    speaker_notes: Optional[str] = ""


class GeneratePresentationRequest(BaseModel):
    startup_name: str = Field(..., description="Startap nomi")
    description: Optional[str] = Field("", description="Startap haqida qisqacha tavsif")
    industry: Optional[str] = Field("IT & Tech", description="Startap sohasi")
    audience: Optional[str] = Field("investor", description="Maqsadli auditoriya (investor, client, partner)")
    language: Optional[str] = Field("uz", description="Prezentatsiya tili: uz, ru, en")
    market_size: Optional[str] = Field(None, description="Bozor hajmi (masalan: $120M TAM)")
    revenue: Optional[str] = Field(None, description="Daromad / MRR ko'rsatkichi")
    team: Optional[str] = Field(None, description="Jamoa tarkibi yoki soni")
    ask_amount: Optional[str] = Field(None, description="So'ralayotgan investitsiya miqdori")
    theme: Optional[str] = Field("cyber_navy", description="Tanlangan mavzu")
    project_id: Optional[int] = Field(None, description="Bog'langan startap loyiha IDsi")


class PresentationData(BaseModel):
    title: str
    theme: str = "cyber_navy"
    language: str = "uz"
    audience: str = "investor"
    slides: List[PitchDeckSlide]


class PresentationResponse(BaseModel):
    id: int
    uuid: str
    title: str
    theme: str
    language: str
    audience: str
    slides: List[Dict[str, Any]]
    share_token: Optional[str] = None
    share_url: Optional[str] = None
    views_count: int = 0
    created_at: datetime
    updated_at: datetime


class UpdatePresentationRequest(BaseModel):
    title: Optional[str] = None
    theme: Optional[str] = None
    slides: List[Dict[str, Any]]


class RewriteSlideRequest(BaseModel):
    text: str
    action: str = "shorten"  # shorten, strengthen, translate
    target_language: Optional[str] = "uz"  # uz, ru, en


class RewriteSlideResponse(BaseModel):
    original: str
    rewritten: str
    action: str
    language: Optional[str] = None


class SharePresentationRequest(BaseModel):
    expires_in_days: Optional[int] = 30


class SharePresentationResponse(BaseModel):
    share_token: str
    share_url: str
    is_public: bool
    views_count: int
    expires_at: Optional[datetime] = None
