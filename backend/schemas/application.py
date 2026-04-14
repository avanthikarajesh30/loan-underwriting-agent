from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ApplicationCreate(BaseModel):
    applicant_name: str = Field(..., min_length=1, max_length=200)
    ssn_last4: str = Field(..., pattern=r"^\d{4}$")
    annual_income: float = Field(..., gt=0)
    employment_years: float = Field(..., ge=0)
    credit_score: int = Field(..., ge=300, le=850)
    debt_to_income: float = Field(..., ge=0, le=1.0)
    loan_amount: float = Field(..., gt=0)
    loan_purpose: str = Field(..., pattern=r"^(purchase|refinance|personal)$")
    property_value: Optional[float] = Field(None, gt=0)
    existing_debts: float = Field(0.0, ge=0)
    payment_history_delinquencies: int = Field(0, ge=0)


class ApplicationResponse(BaseModel):
    id: str
    applicant_name: str
    ssn_last4: str
    annual_income: float
    employment_years: float
    credit_score: int
    debt_to_income: float
    loan_amount: float
    loan_purpose: str
    property_value: Optional[float]
    existing_debts: float
    payment_history_delinquencies: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
