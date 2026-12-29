from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import get_db
from app.models import User, UserProfile
from app.schemas.auth import LoginRequest, ProfileResponse, ProfileUpdateRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.activity import log_activity

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        preferred_language=payload.preferred_language,
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id))
    log_activity(db, user.id, "register", "Account created")
    db.commit()
    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    log_activity(db, user.id, "login", "Signed in")
    db.commit()
    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)) -> User:
    return user


profile_router = APIRouter(prefix="/api/profile", tags=["profile"])


@profile_router.get("", response_model=ProfileResponse)
def get_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> UserProfile:
    profile = user.profile or UserProfile(user_id=user.id)
    if not user.profile:
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@profile_router.put("", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    data = payload.model_dump(exclude_unset=True)
    profile_fields = {
        "education_level",
        "academic_year",
        "field_of_study",
        "country",
        "age",
        "gpa",
        "other_qualifications",
    }
    if "full_name" in data and data["full_name"]:
        user.full_name = data["full_name"]
    if "preferred_language" in data and data["preferred_language"]:
        user.preferred_language = data["preferred_language"]
    if "timezone" in data and data["timezone"]:
        user.timezone = data["timezone"]
    profile = user.profile or UserProfile(user_id=user.id)
    for field in profile_fields:
        if field in data:
            setattr(profile, field, data[field])
    db.add(profile)
    log_activity(db, user.id, "profile_updated", "Profile updated")
    db.commit()
    db.refresh(user)
    return user
