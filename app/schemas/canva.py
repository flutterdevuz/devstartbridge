from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class CanvaConnectResponse(BaseModel):
    authorize_url: str
    state: str
    code_challenge: str


class CanvaStatusResponse(BaseModel):
    is_connected: bool
    canva_user_name: Optional[str] = None
    canva_user_id: Optional[str] = None
    connected_at: Optional[datetime] = None


class CanvaCreateDesignRequest(BaseModel):
    title: str = Field(..., description="Dizayn sarlavhasi", min_length=1)
    design_type: str = Field(default="presentation", description="Dizayn turi: presentation, doc, whiteboard, social_media")


class CanvaExportRequest(BaseModel):
    format: str = Field(default="pdf", description="Eksport formati: pdf, png, jpg")


class CanvaDesignItem(BaseModel):
    id: str
    title: str
    urls: Dict[str, str]
    thumbnail: Optional[Dict[str, Any]] = None
    created_at: Optional[int] = None
    updated_at: Optional[int] = None


class CanvaListDesignsResponse(BaseModel):
    items: List[CanvaDesignItem] = []
    continuation: Optional[str] = None
