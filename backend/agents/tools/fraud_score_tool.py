"""CrewAI tool wrapping fraud detection autoencoder inference."""
from __future__ import annotations

import json
from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from backend.services.model_service import ModelService


class FraudScoreInput(BaseModel):
    application_json: str = Field(
        description="JSON string of the loan application data"
    )


class FraudScoreTool(BaseTool):
    name: str = "fraud_anomaly_scorer"
    description: str = (
        "Runs the fraud detection autoencoder on applicant data and returns "
        "an anomaly score (reconstruction error). Higher scores indicate "
        "greater likelihood of fraud. Also returns whether the score exceeds "
        "the fraud detection threshold."
    )
    args_schema: Type[BaseModel] = FraudScoreInput

    def _run(self, application_json: str) -> str:
        try:
            application = json.loads(application_json)
        except json.JSONDecodeError:
            return json.dumps({"error": "Invalid JSON input"})

        model_service = ModelService.get_instance()
        try:
            score, is_suspicious = model_service.predict_fraud(application)
            threshold = model_service.fraud_threshold
            return json.dumps({
                "anomaly_score": round(score, 6),
                "threshold": round(threshold, 6),
                "is_suspicious": is_suspicious,
                "score_to_threshold_ratio": round(score / threshold, 2) if threshold > 0 else None,
            })
        except RuntimeError as e:
            return json.dumps({"error": str(e)})
