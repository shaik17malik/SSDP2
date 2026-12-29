from typing import Dict, Optional
from pydantic import BaseModel, Field


class ActivityReviewRequest(BaseModel):
    rubric_scores: Dict[str, int] = Field(
        ...,
        description="Mapping of rubric criterion id/name -> score (0-100 or 0-max_points).",
    )
    feedback: str = Field(..., min_length=5, max_length=2000)
    status: str = Field(
        default="reviewed",
        pattern="^(reviewed|revision_required)$",
    )
