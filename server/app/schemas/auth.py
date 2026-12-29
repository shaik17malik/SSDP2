from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
import re


USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.-]{3,30}$")


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    username: Optional[str] = Field(default=None, min_length=3, max_length=30)
    usn: str = Field(..., min_length=4, max_length=32)
    course: str = Field(default="B.E", pattern="^(B\\.E|B\\.Tech|B\\.Com|B\\.Sc)$")
    semester: Optional[int] = Field(default=None, ge=1, le=8)
    branch: Optional[str] = Field(default=None, max_length=120)
    email: EmailStr
    institute_id: Optional[str] = None
    institute_name: str = Field(..., min_length=2, max_length=200)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not cleaned:
            return None
        if not USERNAME_RE.match(cleaned):
            raise ValueError(
                "Username must be 3-30 characters and contain only letters, numbers, '.', '_' or '-'."
            )
        return cleaned.lower()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=8, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=24)
    department: Optional[str] = Field(default=None, max_length=100)
    designation: Optional[str] = Field(default=None, max_length=100)
    institute_name: Optional[str] = Field(default=None, max_length=200)
    course: Optional[str] = Field(default=None, max_length=100)
    branch: Optional[str] = Field(default=None, max_length=120)
    semester: Optional[int] = Field(default=None, ge=1, le=8)
    avatar_url: Optional[str] = Field(default=None, max_length=500)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


class NotificationPreferencesRequest(BaseModel):
    weekly_assessment_reminders: bool = True
    class_module_alerts: bool = True
    streak_progress_notifications: bool = True
