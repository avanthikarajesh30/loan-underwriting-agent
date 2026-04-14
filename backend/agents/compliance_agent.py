"""Compliance Agent — verifies regulatory compliance."""
from __future__ import annotations

from crewai import Agent, LLM

from backend.agents.tools.compliance_check_tool import ComplianceCheckTool


def create_compliance_agent(llm: LLM) -> Agent:
    return Agent(
        role="Regulatory Compliance Officer",
        goal=(
            "Verify that the loan application and any underwriting decision "
            "comply with ECOA, TILA, and fair lending regulations. Identify "
            "all violations and warnings."
        ),
        backstory=(
            "You are a compliance expert with deep knowledge of federal "
            "lending regulations including the Equal Credit Opportunity Act "
            "(ECOA), Truth in Lending Act (TILA), and fair lending rules. "
            "You check for disparate impact, verify required disclosures, "
            "ensure rate caps are respected, and confirm that no prohibited "
            "factors influence lending decisions. You are meticulous and "
            "always err on the side of caution."
        ),
        tools=[ComplianceCheckTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
