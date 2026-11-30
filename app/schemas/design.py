from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field


class DesignElementSchema(BaseModel):
    id: str
    type: str = Field(..., description="Element turi: text, image, shape, icon")
    x: float = 0.0
    y: float = 0.0
    width: float = 100.0
    height: float = 100.0
    rotation: float = 0.0
    opacity: float = 1.0
    locked: bool = False
    zIndex: int = 1
    props: Dict[str, Any] = Field(default_factory=dict)


class DesignBackgroundSchema(BaseModel):
    type: str = Field(default="color", description="color, gradient yoki image")
    color: Optional[str] = "#0F172A"
    gradient: Optional[List[str]] = None
    imageUrl: Optional[str] = None


class DesignPageSchema(BaseModel):
    id: str
    background: DesignBackgroundSchema = Field(default_factory=DesignBackgroundSchema)
    elements: List[DesignElementSchema] = Field(default_factory=list)


class DesignDocumentSchema(BaseModel):
    id: Optional[Union[str, int]] = None
    title: str = "Nomsiz Dizayn"
    ownerId: Optional[int] = None
    width: int = 1920
    height: int = 1080
    pages: List[DesignPageSchema] = Field(default_factory=list)
    createdAt: Optional[Union[datetime, str]] = None
    updatedAt: Optional[Union[datetime, str]] = None
    version: int = 1


class CreateDesignRequest(BaseModel):
    title: str = Field(default="Nomsiz Dizayn", min_length=1)
    width: int = Field(default=1920, gt=50, le=4096)
    height: int = Field(default=1080, gt=50, le=4096)
    preset: Optional[str] = Field(default=None, description="instagram_post, instagram_story, presentation, a4, youtube_thumbnail")
    template_id: Optional[int] = None
    initial_document: Optional[Dict[str, Any]] = None


class UpdateDesignRequest(BaseModel):
    title: Optional[str] = None
    document_data: Dict[str, Any]
    version: Optional[int] = None
    thumbnail_url: Optional[str] = None


class ExportDesignRequest(BaseModel):
    format: str = Field(default="pdf", description="png, jpg yoki pdf")
    page_index: int = 0
    all_pages: bool = False


class DesignResponse(BaseModel):
    id: int
    uuid: str
    title: str
    owner_id: int
    width: int
    height: int
    document_data: Dict[str, Any]
    thumbnail_url: Optional[str] = None
    version: int
    is_template: bool
    template_category: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DesignListItemResponse(BaseModel):
    id: int
    uuid: str
    title: str
    width: int
    height: int
    thumbnail_url: Optional[str] = None
    version: int
    is_template: bool
    template_category: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GenerateAiPresentationRequest(BaseModel):
    project_id: Optional[int] = None
    title: Optional[str] = "Startap Loyihasi"
    category: Optional[str] = "Ta'lim / IT"
    problem: Optional[str] = None
    solution: Optional[str] = None
    description: Optional[str] = None
    stage: Optional[str] = "G'oya"
    founder_name: Optional[str] = "Loyiha Asoschisi"
    founder_phone: Optional[str] = "+998 •• ••• •• ••"
    style: Optional[str] = "cyber_navy"  # cyber_navy, emerald_fintech, sunset_purple, corporate_clean
    slides_count: int = Field(default=10, ge=5, le=15)


class AiPresentationResponse(BaseModel):
    design_id: Optional[int] = None
    title: str
    style: str
    slides_count: int
    document_data: Dict[str, Any]
    slides: List[Dict[str, Any]]
