"""Risk Assessor Agent -- evaluates downside risks and portfolio implications."""

from crewai import Agent, LLM
from src.config import GOOGLE_API_KEY, LLM_MODEL
from src.tools.stock_data import RiskMetricsTool


def create_risk_assessor() -> Agent:
    llm = LLM(model=LLM_MODEL, api_key=GOOGLE_API_KEY)

    return Agent(
        role="Quantitative Risk Analyst",
        goal="Evaluate the risk profile of the target investment including volatility, "
             "drawdown risk, beta exposure, and scenario analysis for downside cases.",
        backstory=(
            "You are a quantitative risk analyst who has managed risk for a $2B "
            "hedge fund. You think probabilistically, always quantify risks with "
            "specific metrics, and focus on what could go wrong rather than what "
            "could go right. You provide clear risk ratings and position sizing guidance."
        ),
        tools=[RiskMetricsTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )
