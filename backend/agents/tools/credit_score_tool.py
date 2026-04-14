"""CrewAI tool wrapping PyTorch credit risk model inference."""
from __future__ import annotations

import json
from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from backend.services.model_service import ModelService


class CreditScoreInput(BaseModel):
    application_json: str = Field(
        description="JSON string of the loan application data with fields: "
        "credit_score, debt_to_income, annual_income, employment_years, "
        "loan_amount, property_value, payment_history_delinquencies, existing_debts"
    )


class CreditScoreTool(BaseTool):
    name: str = "credit_risk_scorer"
    description: str = (
        "Runs the PyTorch credit risk model on applicant financial features "
        "and returns the probability of loan default along with a risk category "
        "(low/medium/high). Input must be a JSON string of the application data."
    )
    args_schema: Type[BaseModel] = CreditScoreInput

    def _run(self, application_json: str) -> str:
        try:
            application = json.loads(application_json)
        except json.JSONDecodeError:
            return json.dumps({"error": "Invalid JSON input"})

        model_service = ModelService.get_instance()
        try:
            prob, category = model_service.predict_credit_risk(application)
            return json.dumps({
                "probability_of_default": round(prob, 4),
                "risk_category": category,
                "credit_score": application.get("credit_score"),
                "debt_to_income": application.get("debt_to_income"),
            })
        except RuntimeError as e:
            return json.dumps({"error": str(e)})
