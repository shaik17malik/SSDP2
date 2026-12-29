from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class HomeworkObjectiveQuestion(BaseModel):
    id: str
    question: str
    options: List[str] = Field(..., min_length=4, max_length=4)
    correct_index: int = Field(..., ge=0, le=3)
    marks: int = Field(default=2, ge=1, le=20)
    explanation: str = ""


class HomeworkCreateRequest(BaseModel):
    module_id: str
    title: str = Field(..., min_length=3, max_length=160)
    instructions: str = Field(..., min_length=10, max_length=3000)
    due_date: str
    max_marks: int = Field(default=20, ge=5, le=100)
    objective_questions: List[HomeworkObjectiveQuestion] = Field(default_factory=list)


class HomeworkEvaluateRequest(BaseModel):
    marks_awarded: float = Field(..., ge=0, le=100)
    feedback: str = Field(..., min_length=3, max_length=2000)
    status: str = Field(default="evaluated", pattern="^(evaluated|revision_required)$")
