"""CrewAI Crew setup — wires agents, tasks, and tools together."""
from __future__ import annotations

import json
from typing import Callable, Optional

from crewai import Crew, Task, Process

from backend.agents.llm_provider import LLMProviderFactory
from backend.agents.credit_risk_agent import create_credit_risk_agent
from backend.agents.fraud_detection_agent import create_fraud_detection_agent
from backend.agents.compliance_agent import create_compliance_agent
from backend.agents.orchestrator_agent import create_orchestrator_agent


def create_underwriting_crew(
    provider: str = None,
    step_callback: Optional[Callable] = None,
) -> Crew:
    """Create a fully configured underwriting Crew."""
    llm = LLMProviderFactory.create(provider)

    # Create agents
    credit_risk_agent = create_credit_risk_agent(llm)
    fraud_agent = create_fraud_detection_agent(llm)
    compliance_agent = create_compliance_agent(llm)
    orchestrator_agent = create_orchestrator_agent(llm)

    # Define tasks
    credit_risk_task = Task(
        description=(
            "Analyze the following loan application and produce a credit risk assessment. "
            "Use the credit_risk_scorer tool to get the model's probability of default. "
            "Pass the application data as a JSON string to the tool.\n\n"
            "Application Data:\n{application_json}\n\n"
            "Provide your analysis including the model score, your expert interpretation, "
            "and any risk factors you identify."
        ),
        expected_output=(
            "A JSON object with keys: risk_score (float 0-1), risk_category (low/medium/high), "
            "key_factors (list of strings), and reasoning (string with detailed analysis)."
        ),
        agent=credit_risk_agent,
    )

    fraud_detection_task = Task(
        description=(
            "Analyze the following loan application for fraud indicators. "
            "Use the fraud_anomaly_scorer tool to get the anomaly score. "
            "Pass the application data as a JSON string to the tool.\n\n"
            "Application Data:\n{application_json}\n\n"
            "Look for inconsistencies between income, employment history, credit score, "
            "and other factors. Explain any red flags."
        ),
        expected_output=(
            "A JSON object with keys: fraud_score (float), is_suspicious (boolean), "
            "flags (list of strings describing red flags), and reasoning (string)."
        ),
        agent=fraud_agent,
    )

    compliance_task = Task(
        description=(
            "Check the following loan application for regulatory compliance. "
            "Use the regulatory_compliance_checker tool. "
            "Pass the application data as a JSON string to the tool.\n\n"
            "Application Data:\n{application_json}\n\n"
            "Review all ECOA, TILA, and fair lending requirements."
        ),
        expected_output=(
            "A JSON object with keys: compliant (boolean), violations (list of strings), "
            "warnings (list of strings), and reasoning (string)."
        ),
        agent=compliance_agent,
    )

    final_decision_task = Task(
        description=(
            "Based on the credit risk assessment, fraud analysis, and compliance check "
            "results from the previous agents, produce a final underwriting decision.\n\n"
            "Decision criteria:\n"
            "- APPROVE if: low/medium credit risk AND not suspicious AND compliant\n"
            "- DENY if: high credit risk OR confirmed fraud indicators OR compliance violations\n"
            "- MANUAL_REVIEW if: borderline cases, moderate risk with warnings, or mixed signals\n\n"
            "Provide a confidence score (0-1) and a clear reasoning summary that an "
            "auditor could review."
        ),
        expected_output=(
            "A JSON object with keys: decision (approved/denied/manual_review), "
            "confidence (float 0-1), reasoning_summary (string with full reasoning chain), "
            "credit_risk_score (float), fraud_score (float), compliance_passed (boolean)."
        ),
        agent=orchestrator_agent,
        context=[credit_risk_task, fraud_detection_task, compliance_task],
    )

    # Assemble crew
    crew = Crew(
        agents=[credit_risk_agent, fraud_agent, compliance_agent, orchestrator_agent],
        tasks=[credit_risk_task, fraud_detection_task, compliance_task, final_decision_task],
        process=Process.sequential,
        verbose=True,
        step_callback=step_callback,
    )

    return crew


def run_underwriting(
    application_data: dict,
    provider: str = None,
    step_callback: Optional[Callable] = None,
) -> str:
    """Run the full underwriting pipeline on an application."""
    application_json = json.dumps(application_data)
    crew = create_underwriting_crew(provider=provider, step_callback=step_callback)
    result = crew.kickoff(inputs={"application_json": application_json})
    return str(result)
