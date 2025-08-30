"""Authentication endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer

from app.schemas.auth import LoginRequest, LoginResponse, UserResponse

router = APIRouter()
security = HTTPBearer()


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest) -> LoginResponse:
    """User login endpoint."""
    # Mock authentication - replace with actual JWT logic
    if request.email == "admin@company.com" and request.password == "password":
        return LoginResponse(
            access_token="mock_jwt_token_here",
            token_type="bearer",
            expires_in=3600,
            user=UserResponse(
                id=1,
                email="admin@company.com",
                full_name="Admin User",
                role="admin",
                permissions=["read", "write", "admin"],
                is_active=True,
            ),
        )
    raise HTTPException(status_code=401, detail="Invalid credentials")


@router.get("/me", response_model=UserResponse)
async def get_current_user(token: str = Depends(security)) -> UserResponse:
    """Get current user information."""
    # Mock user data - replace with actual JWT validation
    return UserResponse(
        id=1,
        email="admin@company.com",
        full_name="Admin User",
        role="admin",
        permissions=["read", "write", "admin"],
        is_active=True,
    )


@router.post("/logout")
async def logout() -> dict[str, str]:
    """User logout endpoint."""
    # Mock logout - replace with actual token invalidation
    return {"message": "Successfully logged out"}


@router.post("/refresh")
async def refresh_token() -> dict[str, str]:
    """Refresh access token."""
    # Mock token refresh - replace with actual JWT refresh logic
    return {"access_token": "new_mock_jwt_token_here"}
