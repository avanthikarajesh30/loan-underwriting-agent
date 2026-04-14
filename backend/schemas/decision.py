from __future__ import annotations

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class AgentTraceResponse(BaseModel):
    id: str
    agent_name: str
    input_data: Optional[str]
    output_data: Optional[str]
    reasoning: Optional[str]
    execution_time_ms: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class DecisionResponse(BaseModel):
    id: str
    application_id: str
    decision: str
    confidence: float
    credit_risk_score: Optional[float]
    fraud_score: Optional[float]
    compliance_passed: Optional[bool]
    reasoning_summary: Optional[str]
    llm_provider_used: Optional[str]
    decided_at: datetime
    traces: List[AgentTraceResponse] = []

    class Config:
        from_attributes = True
