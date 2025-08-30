"""Candidate management endpoints."""

from fastapi import APIRouter, HTTPException

from app.schemas.candidates import CandidateListResponse, CandidateResponse

router = APIRouter()


@router.get("/", response_model=CandidateListResponse)
async def get_candidates() -> CandidateListResponse:
    """Get all candidates."""
    # Mock data - replace with actual database queries
    candidates = [
        CandidateResponse(
            id=1,
            first_name="John",
            last_name="Doe",
            email="john.doe@email.com",
            phone="+1-555-0123",
            position="Software Engineer",
            status="interviewing",
            experience_years=3,
            skills=["Python", "React", "PostgreSQL"],
            resume_url="https://example.com/resume1.pdf",
            created_at="2024-01-15T10:00:00Z",
        ),
        CandidateResponse(
            id=2,
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@email.com",
            phone="+1-555-0124",
            position="Marketing Manager",
            status="applied",
            experience_years=5,
            skills=["Digital Marketing", "SEO", "Analytics"],
            resume_url="https://example.com/resume2.pdf",
            created_at="2024-01-14T14:30:00Z",
        ),
    ]
    return CandidateListResponse(candidates=candidates, total=2)


@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(candidate_id: int) -> CandidateResponse:
    """Get a specific candidate by ID."""
    # Mock data - replace with actual database query
    if candidate_id == 1:
        return CandidateResponse(
            id=1,
            first_name="John",
            last_name="Doe",
            email="john.doe@email.com",
            phone="+1-555-0123",
            position="Software Engineer",
            status="interviewing",
            experience_years=3,
            skills=["Python", "React", "PostgreSQL"],
            resume_url="https://example.com/resume1.pdf",
            created_at="2024-01-15T10:00:00Z",
        )
    raise HTTPException(status_code=404, detail="Candidate not found")
