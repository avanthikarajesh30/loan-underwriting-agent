"""Underwriting service — bridges API, CrewAI agents, and database."""
from __future__ import annotations

import json
import time
import traceback
from typing import Optional

from backend.database import SessionLocal
from backend.db import crud
from backend.agents.crew_setup import run_underwriting
from backend.config import settings


class UnderwritingService:
    """Orchestrates the full underwriting pipeline."""

    def run_underwriting(self, application_id: str, provider: Optional[str] = None):
        """Run the multi-agent underwriting process (called as background task)."""
        db = SessionLocal()
        try:
            # Fetch application
            app = crud.get_application(db, application_id)
            if not app:
                print(f"Application {application_id} not found")
                return

            # Build application data dict for agents
            app_data = {
                "applicant_name": app.applicant_name,
                "annual_income": app.annual_income,
                "employment_years": app.employment_years,
                "credit_score": app.credit_score,
                "debt_to_income": app.debt_to_income,
                "loan_amount": app.loan_amount,
                "loan_purpose": app.loan_purpose,
                "property_value": app.property_value,
                "existing_debts": app.existing_debts,
                "payment_history_delinquencies": app.payment_history_delinquencies,
            }

            provider = provider or settings.llm_provider
            start_time = time.time()

            # Run CrewAI pipeline
            result_text = run_underwriting(app_data, provider=provider)
            elapsed_ms = int((time.time() - start_time) * 1000)

            # Parse the orchestrator's output
            decision_data = self._parse_decision(result_text)

            # Save decision
            decision = crud.create_decision(
                db,
                application_id=application_id,
                decision=decision_data.get("decision", "manual_review"),
                confidence=decision_data.get("confidence", 0.5),
                credit_risk_score=decision_data.get("credit_risk_score"),
                fraud_score=decision_data.get("fraud_score"),
                compliance_passed=decision_data.get("compliance_passed"),
                reasoning_summary=decision_data.get("reasoning_summary", result_text),
                llm_provider_used=provider,
            )

            # Save agent trace for the final decision
            crud.create_trace(
                db,
                decision_id=decision.id,
                agent_name="orchestrator",
                input_data=json.dumps(app_data),
                output_data=result_text[:5000],
                reasoning=decision_data.get("reasoning_summary", ""),
                execution_time_ms=elapsed_ms,
            )

            # Update application status
            crud.update_application_status(db, application_id, "decided")
            print(f"Underwriting complete for {application_id}: {decision_data.get('decision')}")

        except Exception as e:
            print(f"Underwriting error for {application_id}: {e}")
            traceback.print_exc()
            # Mark as failed and save error
            try:
                crud.update_application_status(db, application_id, "decided")
                crud.create_decision(
                    db,
                    application_id=application_id,
                    decision="manual_review",
                    confidence=0.0,
                    reasoning_summary=f"Error during underwriting: {str(e)}",
                    llm_provider_used=provider or settings.llm_provider,
                )
            except Exception:
                traceback.print_exc()
        finally:
            db.close()

    def _parse_decision(self, result_text: str) -> dict:
        """Extract structured decision from agent output."""
        # Try direct JSON parse
        try:
            data = json.loads(result_text)
            if isinstance(data, dict) and "decision" in data:
                return data
        except (json.JSONDecodeError, TypeError):
            pass

        # Try to find JSON block in text
        import re
        json_match = re.search(r'\{[^{}]*"decision"[^{}]*\}', result_text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                return data
            except json.JSONDecodeError:
                pass

        # Fallback: extract what we can from text
        result_lower = result_text.lower()
        if "approved" in result_lower and "denied" not in result_lower:
            decision = "approved"
        elif "denied" in result_lower or "deny" in result_lower:
            decision = "denied"
        else:
            decision = "manual_review"

        return {
            "decision": decision,
            "confidence": 0.5,
            "reasoning_summary": result_text[:2000],
        }
