"""FastAPI application entry point."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.database import init_db
from backend.services.model_service import ModelService
from backend.api.health import router as health_router
from backend.api.applications import router as applications_router
from backend.api.decisions import router as decisions_router
from backend.api.models_mgmt import router as models_router

app = FastAPI(
    title="Loan Underwriting Agent",
    description="Multi-Agent Loan Underwriting System with PyTorch ML and CrewAI",
    version="0.1.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(health_router)
app.include_router(applications_router)
app.include_router(decisions_router)
app.include_router(models_router)


@app.on_event("startup")
def startup_event():
    """Initialize database and load ML models on startup."""
    init_db()
    print("Database initialized.")

    model_service = ModelService.get_instance()
    try:
        model_service.load_models()
    except Exception as e:
        print(f"Warning: Could not load ML models: {e}")
        print("Run 'make generate-data && make train-all' to train models first.")


@app.get("/")
def root():
    return {
        "name": "Loan Underwriting Agent",
        "version": "0.1.0",
        "docs": "/docs",
    }
