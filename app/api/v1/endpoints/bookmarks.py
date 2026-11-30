from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.bookmark import Bookmark, BookmarkType
from app.schemas.bookmark import BookmarkToggleRequest, BookmarkToggleResponse, BookmarkItemResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/bookmarks", tags=["Saqlanganlar (Bookmarks)"])


@router.post(
    "/toggle",
    response_model=BookmarkToggleResponse,
    summary="Nomzod yoki Vakansiyani saqlash / saqlanganlardan o'chirish (Bookmark)"
)
def toggle_bookmark(
    req: BookmarkToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Kartochkalardagi saqlash belgisi (Bookmark ribbon):**
    - `CANDIDATE`: Mutaxassisni saqlash
    - `VACANCY`: Startap vakansiyasini saqlash
    """
    existing = db.query(Bookmark).filter(
        Bookmark.user_id == current_user.id,
        Bookmark.item_type == req.item_type,
        Bookmark.item_id == req.item_id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return BookmarkToggleResponse(
            is_bookmarked=False,
            message="Saqlanganlardan olib tashlandi",
            item_type=req.item_type,
            item_id=req.item_id
        )
    else:
        new_bm = Bookmark(
            user_id=current_user.id,
            item_type=req.item_type,
            item_id=req.item_id
        )
        db.add(new_bm)
        db.commit()
        return BookmarkToggleResponse(
            is_bookmarked=True,
            message="Saqlanganlarga qo'shildi",
            item_type=req.item_type,
            item_id=req.item_id
        )


@router.get(
    "",
    response_model=List[BookmarkItemResponse],
    summary="Mening barcha saqlanganlarim ro'yxati"
)
def list_my_bookmarks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Bookmark).filter(Bookmark.user_id == current_user.id).order_by(Bookmark.created_at.desc()).all()
