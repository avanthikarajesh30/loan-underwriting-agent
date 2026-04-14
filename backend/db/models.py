from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from backend.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id = Column(String, primary_key=True, default=generate_uuid)
    applicant_name = Column(String, nullable=False)
    ssn_last4 = Column(String(4), nullable=False)
    annual_income = Column(Float, nullable=False)
    employment_years = Column(Float, nullable=False)
    credit_score = Column(Integer, nullable=False)
    debt_to_income = Column(Float, nullable=False)
    loan_amount = Column(Float, nullable=False)
    loan_purpose = Column(String, nullable=False)  # purchase / refinance / personal
    property_value = Column(Float, nullable=True)
    existing_debts = Column(Float, nullable=False, default=0.0)
    payment_history_delinquencies = Column(Integer, nullable=False, default=0)
    status = Column(String, nullable=False, default="pending")  # pending / processing / decided
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    decision = relationship("UnderwritingDecision", back_populates="application", uselist=False)


class UnderwritingDecision(Base):
    __tablename__ = "underwriting_decisions"

    id = Column(String, primary_key=True, default=generate_uuid)
    application_id = Column(String, ForeignKey("loan_applications.id"), nullable=False, unique=True)
    decision = Column(String, nullable=False)  # approved / denied / manual_review
    confidence = Column(Float, nullable=False)
    credit_risk_score = Column(Float, nullable=True)
    fraud_score = Column(Float, nullable=True)
    compliance_passed = Column(Boolean, nullable=True)
    reasoning_summary = Column(Text, nullable=True)
    llm_provider_used = Column(String, nullable=True)
    decided_at = Column(DateTime, default=datetime.utcnow)

    application = relationship("LoanApplication", back_populates="decision")
    traces = relationship("AgentTrace", back_populates="decision", cascade="all, delete-orphan")


class AgentTrace(Base):
    __tablename__ = "agent_traces"

    id = Column(String, primary_key=True, default=generate_uuid)
    decision_id = Column(String, ForeignKey("underwriting_decisions.id"), nullable=False)
    agent_name = Column(String, nullable=False)  # credit_risk / fraud / compliance / orchestrator
    input_data = Column(Text, nullable=True)  # JSON
    output_data = Column(Text, nullable=True)  # JSON
    reasoning = Column(Text, nullable=True)
    execution_time_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    decision = relationship("UnderwritingDecision", back_populates="traces")
