from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.blog import BlogPost
from app.dependencies import get_current_user

router = APIRouter(prefix="/blog", tags=["Blog va Maqolalar (Blog & Articles)"])


# --- Sxemalar ---

class BlogPostResponse(BaseModel):
    id: int
    author_name: str
    author_role: str
    author_avatar_url: Optional[str] = None
    published_date: str
    title: str
    summary: str
    content: Optional[str] = None
    image_url: Optional[str] = None
    tags: List[str] = []
    views_count: int
    created_at: datetime


class CreateBlogPostRequest(BaseModel):
    title: str = Field(..., example="Advancements in Minimally Invasive Cardiac Surgery and Patient Outcomes")
    summary: str = Field(..., example="The shift towards robotic-assisted techniques is transforming surgical precision and improving recovery times.")
    content: Optional[str] = Field(None, example="To'liq maqola matni...")
    author_name: Optional[str] = Field("Dr. Elena Rodriguez", example="Dr. Elena Rodriguez")
    author_role: Optional[str] = Field("Chief of Cardiology", example="Chief of Cardiology")
    author_avatar_url: Optional[str] = Field(None, example="/uploads/blog/elena.jpg")
    published_date: Optional[str] = Field("12.03.2026", example="12.03.2026")
    image_url: Optional[str] = Field(None, example="/uploads/blog/cardiac_surgery.jpg")
    tags: Optional[List[str]] = Field(default=["Tech", "Healthcare", "Surgery"])


class UpdateBlogPostRequest(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    published_date: Optional[str] = None
    image_url: Optional[str] = None
    tags: Optional[List[str]] = None


class ShareResponse(BaseModel):
    post_id: int
    share_url: str
    share_title: str
    message: str


# --- Marshrutlar ---

@router.get(
    "",
    response_model=List[BlogPostResponse],
    summary="Barcha blog maqolalari ('Blog' ekrani)"
)
def list_blog_posts(
    search: Optional[str] = Query(None, description="Sarlavha yoki tavsif bo'yicha qidiruv"),
    tag: Optional[str] = Query(None, description="Teg bo'yicha saralash"),
    db: Session = Depends(get_db)
):
    """
    **Blog ekrani:**
    - Muallif: Dr. Elena Rodriguez (Chief of Cardiology)
    - Sana: 12.03.2026
    - Sarlavha: Advancements in Minimally Invasive Cardiac Surgery and Patient Outcomes
    - Tavsif: The shift towards robotic-assisted techniques is...
    - Kardiogramma / Texnologik rasm
    - 'Share' va 'Edit' kontekst menyulari
    """
    query = db.query(BlogPost)
    if search:
        query = query.filter(
            (BlogPost.title.ilike(f"%{search}%")) |
            (BlogPost.summary.ilike(f"%{search}%"))
        )

    posts = query.order_by(BlogPost.created_at.desc()).all()
    if tag:
        posts = [p for p in posts if p.tags and tag.lower() in [t.lower() for t in p.tags]]

    return [
        BlogPostResponse(
            id=p.id,
            author_name=p.author_name,
            author_role=p.author_role,
            author_avatar_url=p.author_avatar_url,
            published_date=p.published_date,
            title=p.title,
            summary=p.summary,
            content=p.content,
            image_url=p.image_url,
            tags=p.tags or [],
            views_count=p.views_count,
            created_at=p.created_at
        ) for p in posts
    ]


@router.get(
    "/{post_id}",
    response_model=BlogPostResponse,
    summary="Maqolaning to'liq matni va tafsilotlari"
)
def get_blog_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Maqola topilmadi.")

    post.views_count += 1
    db.commit()
    db.refresh(post)

    return BlogPostResponse(
        id=post.id,
        author_name=post.author_name,
        author_role=post.author_role,
        author_avatar_url=post.author_avatar_url,
        published_date=post.published_date,
        title=post.title,
        summary=post.summary,
        content=post.content,
        image_url=post.image_url,
        tags=post.tags or [],
        views_count=post.views_count,
        created_at=post.created_at
    )


@router.post(
    "",
    response_model=BlogPostResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yangi blog maqolasi yaratish"
)
def create_blog_post(
    req: CreateBlogPostRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    post = BlogPost(
        author_id=current_user.id,
        author_name=req.author_name or current_user.full_name,
        author_role=req.author_role or "Muallif",
        author_avatar_url=req.author_avatar_url or current_user.avatar_url,
        published_date=req.published_date or datetime.utcnow().strftime("%d.%m.%Y"),
        title=req.title,
        summary=req.summary,
        content=req.content,
        image_url=req.image_url,
        tags=req.tags or []
    )
    db.add(post)
    db.commit()
    db.refresh(post)

    return BlogPostResponse(
        id=post.id,
        author_name=post.author_name,
        author_role=post.author_role,
        author_avatar_url=post.author_avatar_url,
        published_date=post.published_date,
        title=post.title,
        summary=post.summary,
        content=post.content,
        image_url=post.image_url,
        tags=post.tags or [],
        views_count=post.views_count,
        created_at=post.created_at
    )


@router.put(
    "/{post_id}",
    response_model=BlogPostResponse,
    summary="Maqolani tahrirlash ('Edit' menyusi)"
)
def update_blog_post(
    post_id: int,
    req: UpdateBlogPostRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Maqola topilmadi.")

    if req.title is not None:
        post.title = req.title
    if req.summary is not None:
        post.summary = req.summary
    if req.content is not None:
        post.content = req.content
    if req.published_date is not None:
        post.published_date = req.published_date
    if req.image_url is not None:
        post.image_url = req.image_url
    if req.tags is not None:
        post.tags = req.tags

    db.commit()
    db.refresh(post)

    return BlogPostResponse(
        id=post.id,
        author_name=post.author_name,
        author_role=post.author_role,
        author_avatar_url=post.author_avatar_url,
        published_date=post.published_date,
        title=post.title,
        summary=post.summary,
        content=post.content,
        image_url=post.image_url,
        tags=post.tags or [],
        views_count=post.views_count,
        created_at=post.created_at
    )


@router.post(
    "/{post_id}/share",
    response_model=ShareResponse,
    summary="Maqolani ulashish ('Share' menyusi)"
)
def share_blog_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Maqola topilmadi.")

    return ShareResponse(
        post_id=post.id,
        share_url=f"https://devstart.uz/blog/{post.id}",
        share_title=post.title,
        message="Ulashish havolasi muvaffaqiyatli shakllantirildi."
    )


@router.delete(
    "/{post_id}",
    summary="Maqolani o'chirish"
)
def delete_blog_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Maqola topilmadi.")

    db.delete(post)
    db.commit()
    return {"message": "Maqola muvaffaqiyatli o'chirildi."}
