from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMModel


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)
    preferred_language: str = Field(default="en", pattern="^(en|my)$")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(ORMModel):
    id: str
    email: EmailStr
    full_name: str
    preferred_language: str
    timezone: str
    created_at: datetime


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    preferred_language: str | None = Field(default=None, pattern="^(en|my)$")
    timezone: str | None = Field(default=None, max_length=64)
    education_level: str | None = None
    academic_year: str | None = None
    field_of_study: str | None = None
    country: str | None = None
    age: int | None = Field(default=None, ge=1, le=120)
    gpa: float | None = Field(default=None, ge=0, le=5)
    other_qualifications: str | None = None


class ProfileResponse(ORMModel):
    education_level: str | None = None
    academic_year: str | None = None
    field_of_study: str | None = None
    country: str | None = None
    age: int | None = None
    gpa: float | None = None
    other_qualifications: str | None = None
