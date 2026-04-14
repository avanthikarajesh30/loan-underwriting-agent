"""Decision and agent trace retrieval endpoints."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.db import crud
from backend.schemas.decision import DecisionResponse, AgentTraceResponse

router = APIRouter(prefix="/api/decisions", tags=["decisions"])


@router.get("/{app_id}", response_model=DecisionResponse)
def get_decision(app_id: str, db: Session = Depends(get_db)):
    decision = crud.get_decision_by_application(db, app_id)
    if not decision:
        raise HTTPException(status_code=404, detail="No decision found for this application")
    return decision


@router.get("/{app_id}/traces", response_model=List[AgentTraceResponse])
def get_traces(app_id: str, db: Session = Depends(get_db)):
    decision = crud.get_decision_by_application(db, app_id)
    if not decision:
        raise HTTPException(status_code=404, detail="No decision found for this application")
    return crud.get_traces_by_decision(db, decision.id)
