from typing import Dict, List
from pydantic import BaseModel, Field


class InterviewSubmitRequest(BaseModel):
    question_id: str = Field(..., min_length=1)
    situation: str = Field(..., min_length=10, max_length=2000)
    task: str = Field(..., min_length=10, max_length=2000)
    action: str = Field(..., min_length=10, max_length=3000)
    result: str = Field(..., min_length=10, max_length=2000)
    self_checklist: Dict[str, bool] = Field(default_factory=dict)
    confidence_rating: int = Field(default=4, ge=1, le=5)
