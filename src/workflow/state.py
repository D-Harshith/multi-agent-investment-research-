"""State definition for the LangGraph workflow."""

from typing import TypedDict, Optional


class ResearchState(TypedDict):
    """State that flows through the LangGraph workflow."""
    ticker: str
    research_depth: str  # "quick", "standard", "deep"
    status: str  # "pending", "in_progress", "completed", "failed"

    # Agent outputs (populated as workflow progresses)
    market_analysis: Optional[str]
    risk_assessment: Optional[str]
    news_analysis: Optional[str]
    final_report: Optional[str]

    # Metadata
    agent_traces: list[dict]  # [{agent, action, timestamp}]
    errors: list[str]
