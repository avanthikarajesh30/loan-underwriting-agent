"""Loan application CRUD and underwriting trigger endpoints."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.db import crud
from backend.schemas.application import ApplicationCreate, ApplicationResponse
from backend.services.underwriting_service import UnderwritingService

router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.post("/", response_model=ApplicationResponse, status_code=201)
def create_application(body: ApplicationCreate, db: Session = Depends(get_db)):
    app = crud.create_application(db, **body.model_dump())
    return app


@router.get("/", response_model=List[ApplicationResponse])
def list_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return crud.list_applications(db, skip=skip, limit=limit)


@router.get("/{app_id}", response_model=ApplicationResponse)
def get_application(app_id: str, db: Session = Depends(get_db)):
    app = crud.get_application(db, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.post("/{app_id}/underwrite")
def trigger_underwriting(
    app_id: str,
    background_tasks: BackgroundTasks,
    provider: str = Query(None, description="LLM provider: claude, openai, or ollama"),
    db: Session = Depends(get_db),
):
    """Trigger the multi-agent underwriting process for an application."""
    app = crud.get_application(db, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if app.status == "processing":
        raise HTTPException(status_code=409, detail="Underwriting already in progress")

    # Update status to processing
    crud.update_application_status(db, app_id, "processing")

    # Run underwriting in background
    service = UnderwritingService()
    background_tasks.add_task(service.run_underwriting, app_id, provider)

    return {"message": "Underwriting started", "application_id": app_id}
