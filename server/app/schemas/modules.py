from typing import List, Optional
from pydantic import BaseModel, Field


class ConceptBlock(BaseModel):
    id: str
    title: str
    summary: str = ""
    explanation: str
    example: str = ""
    table_headers: List[str] = Field(default_factory=list)
    table_rows: List[List[str]] = Field(default_factory=list)


class FormulaRuleBlock(BaseModel):
    id: str
    title: str
    formula: str
    note: str = ""


class SolvedExampleBlock(BaseModel):
    id: str
    difficulty: str = Field(default="Easy", pattern="^(Easy|Intermediate|Advanced)$")
    question: str
    steps: List[str] = Field(default_factory=list)
    answer: str
    explanation: str


class PracticeQuestionBlock(BaseModel):
    id: str
    difficulty: str = Field(default="Easy", pattern="^(Easy|Intermediate|Advanced)$")
    question: str
    options: List[str] = Field(..., min_length=4, max_length=4)
    correct_index: int = Field(..., ge=0, le=3)
    explanation: str


class ModuleCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=160)
    section: str = Field(
        ...,
        pattern="^(Quantitative Aptitude|Logical Reasoning|Verbal Ability)$",
    )
    difficulty: str = Field(default="Beginner", pattern="^(Beginner|Intermediate|Advanced)$")
    description: str = Field(..., min_length=10, max_length=1000)
    estimated_minutes: int = Field(default=45, ge=5, le=600)
    is_published: bool = True
    introduction: str = ""
    concepts: List[ConceptBlock] = Field(default_factory=list)
    formulas_and_shortcuts: List[FormulaRuleBlock] = Field(default_factory=list)
    solved_examples: List[SolvedExampleBlock] = Field(default_factory=list)
    practice_questions: List[PracticeQuestionBlock] = Field(default_factory=list)


class ModuleUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=160)
    section: Optional[str] = Field(
        default=None,
        pattern="^(Quantitative Aptitude|Logical Reasoning|Verbal Ability)$",
    )
    difficulty: Optional[str] = Field(default=None, pattern="^(Beginner|Intermediate|Advanced)$")
    description: Optional[str] = Field(default=None, min_length=10, max_length=1000)
    estimated_minutes: Optional[int] = Field(default=None, ge=5, le=600)
    is_published: Optional[bool] = None
    is_archived: Optional[bool] = None
    introduction: Optional[str] = None
    concepts: Optional[List[ConceptBlock]] = None
    formulas_and_shortcuts: Optional[List[FormulaRuleBlock]] = None
    solved_examples: Optional[List[SolvedExampleBlock]] = None
    practice_questions: Optional[List[PracticeQuestionBlock]] = None


class ModuleProgressUpdateRequest(BaseModel):
    completed_concepts: List[str] = Field(default_factory=list)
    viewed_intro: bool = False
    viewed_formulas: bool = False
    viewed_examples: bool = False


class PracticeSubmitRequest(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict)


class SectionToggleRequest(BaseModel):
    is_active: Optional[bool] = None
    description: Optional[str] = None
