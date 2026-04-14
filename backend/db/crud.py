from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from backend.db.models import LoanApplication, UnderwritingDecision, AgentTrace


# --- Loan Applications ---

def create_application(db: Session, **kwargs) -> LoanApplication:
    app = LoanApplication(**kwargs)
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


def get_application(db: Session, app_id: str) -> Optional[LoanApplication]:
    return db.query(LoanApplication).filter(LoanApplication.id == app_id).first()


def list_applications(db: Session, skip: int = 0, limit: int = 50) -> List[LoanApplication]:
    return (
        db.query(LoanApplication)
        .order_by(LoanApplication.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_application_status(db: Session, app_id: str, status: str) -> Optional[LoanApplication]:
    app = get_application(db, app_id)
    if app:
        app.status = status
        db.commit()
        db.refresh(app)
    return app


# --- Underwriting Decisions ---

def create_decision(db: Session, **kwargs) -> UnderwritingDecision:
    decision = UnderwritingDecision(**kwargs)
    db.add(decision)
    db.commit()
    db.refresh(decision)
    return decision


def get_decision_by_application(db: Session, app_id: str) -> Optional[UnderwritingDecision]:
    return (
        db.query(UnderwritingDecision)
        .filter(UnderwritingDecision.application_id == app_id)
        .first()
    )


# --- Agent Traces ---

def create_trace(db: Session, **kwargs) -> AgentTrace:
    trace = AgentTrace(**kwargs)
    db.add(trace)
    db.commit()
    db.refresh(trace)
    return trace


def get_traces_by_decision(db: Session, decision_id: str) -> List[AgentTrace]:
    return (
        db.query(AgentTrace)
        .filter(AgentTrace.decision_id == decision_id)
        .order_by(AgentTrace.created_at.asc())
        .all()
    )
