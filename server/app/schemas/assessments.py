from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class AssessmentSubmitRequest(BaseModel):
    attempt_token: Optional[str] = None
    question_ids: List[str] = Field(default_factory=list)
    answers: Dict[str, int] = Field(
        default_factory=dict,
        description="Mapping of question_id -> selected option index (0-3).",
    )
    time_taken_seconds: int = Field(default=0, ge=0, le=14400)
    auto_submitted: bool = False


class QuestionBankCreateRequest(BaseModel):
    section: str = Field(
        ...,
        pattern="^(Quantitative Aptitude|Logical Reasoning|Verbal Ability)$",
    )
    module_name: str = Field(..., min_length=2, max_length=160)
    question_text: str = Field(..., min_length=8, max_length=2000)
    options: List[str] = Field(..., min_length=4, max_length=4)
    correct_index: int = Field(..., ge=0, le=3)
    explanation: str = Field(..., min_length=5, max_length=2000)
    difficulty: str = Field(default="Easy", pattern="^(Easy|Intermediate|Advanced)$")
    marks: int = Field(default=1, ge=1, le=10)
    image_url: Optional[str] = None


class QuestionBankUpdateRequest(BaseModel):
    section: Optional[str] = Field(
        default=None,
        pattern="^(Quantitative Aptitude|Logical Reasoning|Verbal Ability)$",
    )
    module_name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    question_text: Optional[str] = Field(default=None, min_length=8, max_length=2000)
    options: Optional[List[str]] = Field(default=None, min_length=4, max_length=4)
    correct_index: Optional[int] = Field(default=None, ge=0, le=3)
    explanation: Optional[str] = Field(default=None, min_length=5, max_length=2000)
    difficulty: Optional[str] = Field(default=None, pattern="^(Easy|Intermediate|Advanced)$")
    marks: Optional[int] = Field(default=None, ge=1, le=10)
    image_url: Optional[str] = None
    is_active: Optional[bool] = None


class AssessmentConfigUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=160)
    week_label: Optional[str] = Field(default=None, pattern="^(Week 1|Week 2|Week 3|Week 4)$")
    description: Optional[str] = Field(default=None, min_length=5, max_length=800)
    question_count: int = Field(default=15, ge=5, le=60)
    duration_minutes: int = Field(default=20, ge=5, le=180)
    marks_per_question: int = Field(default=1, ge=1, le=10)
    difficulty_distribution: Dict[str, int] = Field(
        default_factory=lambda: {"Easy": 40, "Intermediate": 40, "Advanced": 20}
    )
    section_distribution: Dict[str, int] = Field(default_factory=dict)
