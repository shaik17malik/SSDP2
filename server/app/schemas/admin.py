from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class CreateFacultyRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    department: str = Field(default="Career & Soft Skills", min_length=2, max_length=100)


class UserStatusRequest(BaseModel):
    is_active: bool


class AssignmentRequest(BaseModel):
    student_id: str
    faculty_id: str


class PlatformSettingsRequest(BaseModel):
    assessment_weight: float = Field(..., ge=0.0, le=1.0)
    activities_weight: float = Field(..., ge=0.0, le=1.0)
    modules_weight: float = Field(..., ge=0.0, le=1.0)
    passing_readiness_threshold: float = Field(default=70.0, ge=0.0, le=100.0)
