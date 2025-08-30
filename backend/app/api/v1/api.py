"""Main API router for version 1 endpoints."""

from fastapi import APIRouter

from app.api.v1.endpoints import analytics, auth, candidates, employees, payroll

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(employees.router, prefix="/employees", tags=["employees"])
api_router.include_router(candidates.router, prefix="/candidates", tags=["candidates"])
api_router.include_router(payroll.router, prefix="/payroll", tags=["payroll"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
