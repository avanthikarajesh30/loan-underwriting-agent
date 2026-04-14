"""Tests for CrewAI tool compliance check (no model dependency)."""
from __future__ import annotations

import json
from backend.agents.tools.compliance_check_tool import ComplianceCheckTool


def test_compliance_passing_application():
    tool = ComplianceCheckTool()
    app = {
        "credit_score": 720,
        "debt_to_income": 0.3,
        "annual_income": 85000,
        "employment_years": 7,
        "loan_amount": 250000,
        "loan_purpose": "purchase",
        "property_value": 350000,
        "existing_debts": 25500,
        "payment_history_delinquencies": 0,
    }
    result = json.loads(tool._run(json.dumps(app)))
    assert result["compliant"] is True
    assert len(result["violations"]) == 0


def test_compliance_high_dti():
    tool = ComplianceCheckTool()
    app = {
        "credit_score": 650,
        "debt_to_income": 0.55,  # Above 43% QM threshold
        "annual_income": 60000,
        "employment_years": 3,
        "loan_amount": 200000,
        "loan_purpose": "purchase",
        "property_value": 300000,
        "existing_debts": 33000,
        "payment_history_delinquencies": 2,
    }
    result = json.loads(tool._run(json.dumps(app)))
    assert result["compliant"] is False
    assert any("dti" in v.lower() or "debt-to-income" in v.lower() for v in result["violations"])


def test_compliance_high_ltv():
    tool = ComplianceCheckTool()
    app = {
        "credit_score": 700,
        "debt_to_income": 0.3,
        "annual_income": 80000,
        "employment_years": 5,
        "loan_amount": 300000,
        "loan_purpose": "purchase",
        "property_value": 300000,  # LTV = 100%
        "existing_debts": 24000,
        "payment_history_delinquencies": 0,
    }
    result = json.loads(tool._run(json.dumps(app)))
    assert result["compliant"] is False


def test_compliance_prohibited_factors():
    tool = ComplianceCheckTool()
    app = {
        "credit_score": 700,
        "debt_to_income": 0.3,
        "annual_income": 80000,
        "employment_years": 5,
        "loan_amount": 200000,
        "loan_purpose": "purchase",
        "property_value": 300000,
        "existing_debts": 24000,
        "payment_history_delinquencies": 0,
        "race": "should_not_be_here",  # ECOA violation
    }
    result = json.loads(tool._run(json.dumps(app)))
    assert result["compliant"] is False
    assert any("ECOA" in v for v in result["violations"])


def test_compliance_invalid_json():
    tool = ComplianceCheckTool()
    result = json.loads(tool._run("not json"))
    assert "error" in result
