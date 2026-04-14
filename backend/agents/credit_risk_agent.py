"""Credit Risk Agent — evaluates applicant creditworthiness."""
from __future__ import annotations

from crewai import Agent, LLM

from backend.agents.tools.credit_score_tool import CreditScoreTool


def create_credit_risk_agent(llm: LLM) -> Agent:
    return Agent(
        role="Senior Credit Risk Analyst",
        goal=(
            "Evaluate the creditworthiness of loan applicants by analyzing "
            "their financial metrics and producing a detailed risk assessment "
            "with a probability of default."
        ),
        backstory=(
            "You are a veteran credit analyst with 20 years of experience in "
            "consumer lending. You rely on quantitative models but also apply "
            "expert judgment to edge cases. You always explain your reasoning "
            "clearly, citing specific data points that drove your assessment. "
            "You understand that credit scores, DTI ratios, employment history, "
            "and payment patterns all contribute to default risk."
        ),
        tools=[CreditScoreTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
