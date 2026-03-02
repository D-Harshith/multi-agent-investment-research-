"""Report Generator Agent -- synthesizes all findings into a final report."""

from crewai import Agent, LLM
from src.config import GOOGLE_API_KEY, LLM_MODEL


def create_report_generator() -> Agent:
    llm = LLM(model=LLM_MODEL, api_key=GOOGLE_API_KEY)

    return Agent(
        role="Chief Investment Strategist",
        goal="Synthesize all research from the market analyst, risk assessor, and news "
             "analyst into a clear, actionable investment research report with a "
             "final recommendation (BUY / HOLD / SELL) and price target rationale.",
        backstory=(
            "You are the Chief Investment Strategist who writes the final research "
            "report. You weigh all inputs -- fundamentals, risk metrics, and news -- "
            "to form a balanced view. Your reports are known for clarity, specificity, "
            "and intellectual honesty about uncertainty. You always structure reports "
            "with an Executive Summary, Key Findings, Risk Assessment, and Recommendation."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )
