"""Fraud Detection Agent — identifies suspicious applications."""
from __future__ import annotations

from crewai import Agent, LLM

from backend.agents.tools.fraud_score_tool import FraudScoreTool


def create_fraud_detection_agent(llm: LLM) -> Agent:
    return Agent(
        role="Fraud Investigation Specialist",
        goal=(
            "Detect potentially fraudulent loan applications by analyzing "
            "anomaly patterns and inconsistencies in applicant data. Flag "
            "any suspicious indicators with detailed explanations."
        ),
        backstory=(
            "You are a forensic financial analyst specializing in fraud "
            "detection with 15 years of experience. You use statistical "
            "anomaly detection models and pattern recognition to identify "
            "suspicious applications. You look for red flags like income "
            "inconsistent with employment history, unusually clean credit "
            "for new applicants, and data patterns that deviate from "
            "legitimate application norms."
        ),
        tools=[FraudScoreTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
