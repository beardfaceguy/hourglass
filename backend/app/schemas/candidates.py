"""Candidate response schemas for the HR system."""

from pydantic import BaseModel


class CandidateResponse(BaseModel):
    """Schema for candidate response."""

    id: int
    first_name: str
    last_name: str
    email: str
    status: str
    application_date: str


class CandidateListResponse(BaseModel):
    """Schema for candidate list response."""

    candidates: list[CandidateResponse]

