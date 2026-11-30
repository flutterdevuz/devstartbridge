from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.bookmark import BookmarkType


class BookmarkToggleRequest(BaseModel):
    item_type: BookmarkType
    item_id: int


class BookmarkToggleResponse(BaseModel):
    is_bookmarked: bool
    message: str
    item_type: BookmarkType
    item_id: int


class BookmarkItemResponse(BaseModel):
    id: int
    user_id: int
    item_type: BookmarkType
    item_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
