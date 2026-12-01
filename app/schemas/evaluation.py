from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class EvaluationCreate(BaseModel):
    repository: str = Field(..., min_length=1, max_length=200)
    commit_sha: str = Field(..., min_length=7, max_length=64)
    branch: str = Field(default="main", min_length=1, max_length=120)
    status: Literal["passed", "failed", "warning"]
    lint_issues: int = Field(default=0, ge=0)
    type_errors: int = Field(default=0, ge=0)
    test_coverage: float = Field(default=0.0, ge=0.0, le=100.0)
    notes: str | None = Field(default=None, max_length=2000)


class EvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    repository: str
    commit_sha: str
    branch: str
    status: str
    lint_issues: int
    type_errors: int
    test_coverage: float
    notes: str | None
    created_at: datetime