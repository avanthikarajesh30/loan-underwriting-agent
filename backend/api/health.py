"""Health check endpoint."""
from __future__ import annotations

from fastapi import APIRouter

from backend.services.model_service import ModelService

router = APIRouter()


@router.get("/health")
def health_check():
    model_service = ModelService.get_instance()
    return {
        "status": "healthy",
        "models": model_service.get_model_status(),
    }
