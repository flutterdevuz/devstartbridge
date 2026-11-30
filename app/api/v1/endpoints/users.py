from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserResponse, UserUpdate
from app.crud.crud_user import get_users, get_user_by_id
from app.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["Foydalanuvchilar (Users)"])


@router.get("", response_model=List[UserResponse], summary="Foydalanuvchilar ro'yxati")
def list_users(
    skip: int = 0,
    limit: int = 50,
    role: Optional[UserRole] = None,
    db: Session = Depends(get_db)
):
    query = db.query(User).filter(User.is_active == True)
    if role:
        query = query.filter(User.role == role)
    return query.offset(skip).limit(limit).all()


@router.get("/{user_id}", response_model=UserResponse, summary="Foydalanuvchini ID orqali olish")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Foydalanuvchi topilmadi."
        )
    return user


@router.patch("/me", response_model=UserResponse, summary="O'z profil ma'lumotlarini yangilash")
def update_profile(
    user_in: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    update_data = user_in.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(current_user, field, val)
    db.commit()
    db.refresh(current_user)
    return current_user
