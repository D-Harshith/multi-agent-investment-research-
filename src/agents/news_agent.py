"""News Agent -- aggregates and analyzes recent news sentiment."""

from crewai import Agent, LLM
from src.config import GOOGLE_API_KEY, LLM_MODEL
from src.tools.news_search import NewsSearchTool


def create_news_agent() -> Agent:
    llm = LLM(model=LLM_MODEL, api_key=GOOGLE_API_KEY)

    return Agent(
        role="Financial News Analyst",
        goal="Aggregate and analyze recent news, earnings reports, analyst opinions, "
             "and market sentiment surrounding the target company.",
        backstory=(
            "You are a financial journalist turned analyst who tracks breaking news, "
            "earnings calls, and analyst upgrades/downgrades. You separate signal from "
            "noise, identify catalysts, and assess how news flow is likely to impact "
            "stock performance in the near term. You always note your sources."
        ),
        tools=[NewsSearchTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )
