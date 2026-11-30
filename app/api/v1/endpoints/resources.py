from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.resource import ProjectResource, ResourceCategory
from app.dependencies import get_current_user

router = APIRouter(prefix="/resources", tags=["Resurslar va Fayllar (Project Resources)"])


class ResourceResponse(BaseModel):
    id: int
    project_id: int
    file_name: str
    category: ResourceCategory
    file_size_kb: float
    file_url: str
    uploader_name: Optional[str] = None
    created_at: datetime


class UploadResourceRequest(BaseModel):
    file_name: str = Field(..., example="Portfolio.pdf")
    category: ResourceCategory = Field(default=ResourceCategory.DOCUMENT, example=ResourceCategory.DOCUMENT)
    file_size_kb: float = Field(default=282.7, example=282.7)
    file_url: str = Field(..., example="/downloads/Portfolio.pdf")


@router.get(
    "/project/{project_id}",
    response_model=List[ResourceResponse],
    summary="Loyiha resurslari va fayllari ('Resurslar' bo'limi)"
)
def list_project_resources(
    project_id: int,
    category: Optional[str] = Query(None, description="Filtr: Barchasi, Hujjat, Code, Figma fayllar"),
    search: Optional[str] = Query(None, description="Fayl nomi bo'yicha qidiruv"),
    db: Session = Depends(get_db)
):
    """
    **Chat menyusidagi '📁 Resurslar' ekrani:**
    - Tablar: Barchasi, Hujjat, Code, Figma fayllar
    - Kartochkalar: Portfolio.pdf (282.7 KB), image1.jpg (282.7 KB), ui-design.fig (282.7 KB)
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")

    query = db.query(ProjectResource).filter(ProjectResource.project_id == project_id)

    if category and category.lower() != "barchasi":
        query = query.filter(ProjectResource.category == category)

    if search:
        query = query.filter(ProjectResource.file_name.ilike(f"%{search}%"))

    items = query.order_by(ProjectResource.created_at.desc()).all()

    results = []
    for it in items:
        results.append(ResourceResponse(
            id=it.id,
            project_id=it.project_id,
            file_name=it.file_name,
            category=it.category,
            file_size_kb=it.file_size_kb,
            file_url=it.file_url,
            uploader_name=it.uploader.full_name if it.uploader else "Jamoa",
            created_at=it.created_at
        ))
    return results


@router.post(
    "/project/{project_id}",
    response_model=ResourceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Loyihaga yangi resurs/fayl biriktirish"
)
def add_project_resource(
    project_id: int,
    req: UploadResourceRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")

    res = ProjectResource(
        project_id=project_id,
        uploader_id=current_user.id,
        file_name=req.file_name,
        category=req.category,
        file_size_kb=req.file_size_kb,
        file_url=req.file_url
    )
    db.add(res)
    db.commit()
    db.refresh(res)

    return ResourceResponse(
        id=res.id,
        project_id=res.project_id,
        file_name=res.file_name,
        category=res.category,
        file_size_kb=res.file_size_kb,
        file_url=res.file_url,
        uploader_name=current_user.full_name,
        created_at=res.created_at
    )
