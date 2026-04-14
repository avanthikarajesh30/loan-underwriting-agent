"""Shared test fixtures."""
from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
import backend.db.models  # noqa: F401


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database for tests.

    Uses StaticPool so the same connection is reused across threads
    (required because TestClient runs in a separate thread).
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine)
    session = TestSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    """FastAPI test client with test database."""
    from backend.api.applications import router as app_router
    from backend.api.decisions import router as dec_router
    from backend.api.health import router as health_router
    from backend.api.models_mgmt import router as models_router

    test_app = FastAPI()
    test_app.include_router(health_router)
    test_app.include_router(app_router)
    test_app.include_router(dec_router)
    test_app.include_router(models_router)

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    test_app.dependency_overrides[get_db] = override_get_db

    with TestClient(test_app) as c:
        yield c


@pytest.fixture
def sample_application():
    """Sample loan application data."""
    return {
        "applicant_name": "Test Applicant",
        "ssn_last4": "1234",
        "annual_income": 85000,
        "employment_years": 7.5,
        "credit_score": 720,
        "debt_to_income": 0.28,
        "loan_amount": 275000,
        "loan_purpose": "purchase",
        "property_value": 350000,
        "existing_debts": 23800,
        "payment_history_delinquencies": 1,
    }
