from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.user import User, SpecialistProfile, UserRole
from app.schemas.user import UserCreate, UserUpdate, SpecialistProfileCreate, SpecialistProfileUpdate
from app.services.security import get_password_hash


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email.lower()).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user_in: UserCreate) -> User:
    db_user = User(
        email=user_in.email.lower(),
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        role=user_in.role,
        phone=user_in.phone,
        telegram_handle=user_in.telegram_handle,
        avatar_url=user_in.avatar_url,
        bio=user_in.bio,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # Agar mutaxassis bo'lsa profilini yaratish
    if user_in.role == UserRole.SPECIALIST:
        profile_data = user_in.specialist_profile
        title = profile_data.title_role if profile_data else "Mutaxassis"
        skills = profile_data.skills if profile_data else []
        exp = profile_data.experience_years if profile_data else 1.0
        
        db_profile = SpecialistProfile(
            user_id=db_user.id,
            title_role=title,
            experience_years=exp,
            skills=skills,
            bio=profile_data.bio if profile_data else user_in.bio,
            portfolio_url=profile_data.portfolio_url if profile_data else None,
            github_url=profile_data.github_url if profile_data else None,
            linkedin_url=profile_data.linkedin_url if profile_data else None,
            hourly_rate=profile_data.hourly_rate if profile_data else None,
            equity_preference=profile_data.equity_preference if profile_data else True,
            availability_status=profile_data.availability_status if profile_data else "AVAILABLE"
        )
        db.add(db_profile)
        db.commit()
        db.refresh(db_user)

    return db_user


def update_specialist_profile(
    db: Session,
    user_id: int,
    profile_in: SpecialistProfileUpdate
) -> Optional[SpecialistProfile]:
    profile = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == user_id).first()
    if not profile:
        profile = SpecialistProfile(user_id=user_id, title_role="Mutaxassis")
        db.add(profile)

    update_data = profile_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)
    return profile
