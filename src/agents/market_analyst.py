"""Market Analyst Agent -- analyzes financial fundamentals and price action."""

from crewai import Agent, LLM
from src.config import GOOGLE_API_KEY, LLM_MODEL
from src.tools.stock_data import StockDataTool, FinancialStatementsTool


def create_market_analyst() -> Agent:
    llm = LLM(model=LLM_MODEL, api_key=GOOGLE_API_KEY)

    return Agent(
        role="Senior Market Analyst",
        goal="Provide comprehensive fundamental and technical analysis of the target "
             "company including valuation metrics, growth trajectory, and competitive positioning.",
        backstory=(
            "You are a seasoned equity research analyst with 15 years of experience "
            "at a top-tier investment bank. You specialize in fundamental analysis, "
            "reading financial statements, and identifying key valuation drivers. "
            "You always cite specific numbers and ratios to support your conclusions."
        ),
        tools=[StockDataTool(), FinancialStatementsTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )
