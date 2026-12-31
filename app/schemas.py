from typing import Literal

from pydantic import BaseModel, Field


class RequirementRequest(BaseModel):
    job_description: str = Field(min_length=20, max_length=20000)


class RequirementResult(BaseModel):
    requirement: str
    status: Literal[
        "SUPPORTED",
        "PARTIALLY_SUPPORTED",
        "NOT_VERIFIED",
        "NOT_FOUND",
    ]
    evidence: list[str]
    matched_terms: list[str]
    explanation: str
    confidence: float = Field(ge=0, le=1)


class ReviewRequest(BaseModel):
    requirement_index: int = Field(ge=0)
    decision: Literal["accepted", "rejected", "needs_review"]
    reviewer_note: str = Field(default="", max_length=1000)