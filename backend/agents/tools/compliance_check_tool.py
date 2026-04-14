"""Deterministic regulatory compliance checker — no LLM dependency."""
from __future__ import annotations

import json
from typing import Type, List

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ComplianceInput(BaseModel):
    application_json: str = Field(
        description="JSON string of the loan application data"
    )


class ComplianceCheckTool(BaseTool):
    name: str = "regulatory_compliance_checker"
    description: str = (
        "Checks a loan application against ECOA, TILA, and fair lending "
        "regulations. Returns a compliance report with pass/fail status, "
        "any violations, and warnings. This is a deterministic rule-based "
        "check — no ML or LLM involved."
    )
    args_schema: Type[BaseModel] = ComplianceInput

    def _run(self, application_json: str) -> str:
        try:
            app = json.loads(application_json)
        except json.JSONDecodeError:
            return json.dumps({"error": "Invalid JSON input"})

        violations: List[str] = []
        warnings: List[str] = []
        checks_passed: List[str] = []

        # --- TILA Checks ---
        # DTI ratio guidelines (QM rule: DTI <= 43%)
        dti = app.get("debt_to_income", 0)
        if dti > 0.43:
            violations.append(
                f"TILA/QM: Debt-to-income ratio ({dti:.1%}) exceeds 43% qualified mortgage threshold"
            )
        elif dti > 0.36:
            warnings.append(
                f"TILA: DTI ratio ({dti:.1%}) is above preferred 36% but within QM limit"
            )
        else:
            checks_passed.append("TILA: DTI ratio within guidelines")

        # Loan-to-value ratio check
        loan_amount = app.get("loan_amount", 0)
        property_value = app.get("property_value")
        if property_value and property_value > 0:
            ltv = loan_amount / property_value
            if ltv > 0.97:
                violations.append(
                    f"LTV ratio ({ltv:.1%}) exceeds 97% — requires additional insurance or denial"
                )
            elif ltv > 0.80:
                warnings.append(
                    f"LTV ratio ({ltv:.1%}) exceeds 80% — private mortgage insurance (PMI) required"
                )
            else:
                checks_passed.append("LTV ratio within standard limits")
        elif app.get("loan_purpose") != "personal":
            warnings.append("No property value provided for non-personal loan")

        # --- ECOA Checks ---
        # Verify no prohibited factors are used (we check that the application
        # does NOT contain prohibited demographic fields)
        prohibited_fields = ["race", "religion", "national_origin", "sex", "marital_status", "age_group"]
        found_prohibited = [f for f in prohibited_fields if f in app]
        if found_prohibited:
            violations.append(
                f"ECOA: Application contains prohibited factors: {', '.join(found_prohibited)}"
            )
        else:
            checks_passed.append("ECOA: No prohibited demographic factors in application data")

        # --- Fair Lending Checks ---
        # Minimum credit score check (cannot deny solely on credit score below 500
        # without additional factors per fair lending guidelines)
        credit_score = app.get("credit_score", 0)
        if credit_score < 500:
            warnings.append(
                f"Fair Lending: Very low credit score ({credit_score}) — ensure denial "
                "is based on multiple factors, not credit score alone"
            )
        else:
            checks_passed.append("Fair Lending: Credit score within acceptable range")

        # --- Income Verification ---
        annual_income = app.get("annual_income", 0)
        employment_years = app.get("employment_years", 0)
        if annual_income > 0 and loan_amount > 0:
            income_to_loan = loan_amount / annual_income
            if income_to_loan > 8:
                warnings.append(
                    f"Loan amount is {income_to_loan:.1f}x annual income — "
                    "verify ability to repay (ATR rule)"
                )
            else:
                checks_passed.append("Ability-to-repay: Loan-to-income ratio acceptable")

        if employment_years < 2:
            warnings.append(
                f"Employment history ({employment_years} years) is below typical 2-year requirement"
            )

        # --- Minimum Loan Standards ---
        if loan_amount < 1000:
            violations.append(f"Loan amount (${loan_amount:,.2f}) below minimum threshold")

        compliant = len(violations) == 0

        return json.dumps({
            "compliant": compliant,
            "violations": violations,
            "warnings": warnings,
            "checks_passed": checks_passed,
            "total_checks": len(violations) + len(warnings) + len(checks_passed),
        })
