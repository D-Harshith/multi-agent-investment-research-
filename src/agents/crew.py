"""CrewAI Crew definition -- orchestrates all agents and tasks."""

from crewai import Crew, Task, Process
from src.agents.market_analyst import create_market_analyst
from src.agents.risk_assessor import create_risk_assessor
from src.agents.news_agent import create_news_agent
from src.agents.report_generator import create_report_generator


def build_research_crew(ticker: str, research_depth: str = "standard") -> Crew:
    """
    Build the investment research crew.

    Args:
        ticker: Stock ticker symbol (e.g., "AAPL")
        research_depth: "quick" (news only), "standard" (all agents), "deep" (extended analysis)
    """

    market_analyst = create_market_analyst()
    risk_assessor = create_risk_assessor()
    news_agent = create_news_agent()
    report_generator = create_report_generator()

    market_analysis_task = Task(
        description=(
            f"Perform a comprehensive fundamental analysis of {ticker}. "
            f"Fetch current stock data and recent financial statements. "
            f"Analyze: P/E ratio vs industry average, revenue/earnings growth trends, "
            f"profit margins, debt levels, and cash flow health. "
            f"Provide specific numbers for every claim."
        ),
        expected_output=(
            "A detailed fundamental analysis report with sections on: "
            "Valuation (P/E, P/S, PEG), Growth (revenue & earnings trends), "
            "Profitability (margins, ROE), Balance Sheet health, "
            "and a preliminary fair value estimate."
        ),
        agent=market_analyst
    )

    risk_assessment_task = Task(
        description=(
            f"Calculate and analyze the risk profile of {ticker}. "
            f"Compute volatility, Sharpe ratio, beta, max drawdown, and VaR. "
            f"Provide context: is this stock riskier or less risky than the market? "
            f"What is the worst-case scenario based on historical data? "
            f"Suggest appropriate position sizing for a moderate-risk portfolio."
        ),
        expected_output=(
            "A quantitative risk assessment with: all key risk metrics with numbers, "
            "comparison to benchmark (SPY), historical drawdown analysis, "
            "risk rating (Low/Medium/High/Very High), "
            "and position sizing recommendation (% of portfolio)."
        ),
        agent=risk_assessor
    )

    news_analysis_task = Task(
        description=(
            f"Search for and analyze the latest news about {ticker}. "
            f"Look for: recent earnings reports, analyst upgrades/downgrades, "
            f"management changes, product launches, regulatory issues, and "
            f"competitive developments. Assess overall sentiment as "
            f"Bullish/Neutral/Bearish with supporting evidence."
        ),
        expected_output=(
            "A news analysis report with: top 5 most impactful recent developments, "
            "overall sentiment assessment (Bullish/Neutral/Bearish) with rationale, "
            "upcoming catalysts to watch, and potential headline risks."
        ),
        agent=news_agent
    )

    synthesis_task = Task(
        description=(
            f"Synthesize all research on {ticker} from the market analyst, "
            f"risk assessor, and news analyst into a final investment research report. "
            f"The report must include: "
            f"1) Executive Summary (2-3 sentences with final recommendation), "
            f"2) Fundamental Analysis Summary, "
            f"3) Risk Assessment Summary, "
            f"4) News & Sentiment Summary, "
            f"5) Investment Thesis (bull case and bear case), "
            f"6) Final Recommendation (BUY/HOLD/SELL) with conviction level "
            f"(High/Medium/Low) and suggested position size."
        ),
        expected_output=(
            "A professional investment research report in markdown format with "
            "all sections listed above. The recommendation must be specific and "
            "actionable with a clear rationale."
        ),
        agent=report_generator,
        context=[market_analysis_task, risk_assessment_task, news_analysis_task]
    )

    if research_depth == "quick":
        tasks = [news_analysis_task, synthesis_task]
        agents = [news_agent, report_generator]
    elif research_depth == "deep":
        tasks = [market_analysis_task, risk_assessment_task, news_analysis_task, synthesis_task]
        agents = [market_analyst, risk_assessor, news_agent, report_generator]
    else:  # standard
        tasks = [market_analysis_task, risk_assessment_task, news_analysis_task, synthesis_task]
        agents = [market_analyst, risk_assessor, news_agent, report_generator]

    return Crew(
        agents=agents,
        tasks=tasks,
        process=Process.sequential,
        verbose=True
    )
