"""
MCP Server exposing financial tools for agent consumption.
Uses the Model Context Protocol to provide standardized tool interfaces.
"""

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
import json
import yfinance as yf
from duckduckgo_search import DDGS
from datetime import datetime, timedelta


server = Server("investment-research-tools")


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_stock_data",
            description="Fetch current and historical stock data for a given ticker symbol. "
                        "Returns price, volume, market cap, P/E ratio, and 52-week range.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "Stock ticker symbol (e.g., AAPL, MSFT, GOOGL)"
                    },
                    "period": {
                        "type": "string",
                        "description": "Historical data period: 1mo, 3mo, 6mo, 1y, 2y, 5y",
                        "default": "6mo"
                    }
                },
                "required": ["ticker"]
            }
        ),
        Tool(
            name="get_financial_statements",
            description="Fetch income statement, balance sheet, and cash flow data for a company.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "Stock ticker symbol"
                    },
                    "statement_type": {
                        "type": "string",
                        "enum": ["income", "balance", "cashflow"],
                        "description": "Type of financial statement to retrieve"
                    }
                },
                "required": ["ticker", "statement_type"]
            }
        ),
        Tool(
            name="search_financial_news",
            description="Search for recent financial news about a company or topic. "
                        "Returns headlines, snippets, and sources.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (e.g., 'AAPL earnings 2025')"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results (1-10)",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="calculate_risk_metrics",
            description="Calculate financial risk metrics including volatility, "
                        "Sharpe ratio, max drawdown, and beta for a given stock.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "Stock ticker symbol"
                    },
                    "benchmark": {
                        "type": "string",
                        "description": "Benchmark ticker for beta calculation",
                        "default": "SPY"
                    },
                    "period": {
                        "type": "string",
                        "description": "Analysis period",
                        "default": "1y"
                    }
                },
                "required": ["ticker"]
            }
        ),
        Tool(
            name="get_sec_filings",
            description="Fetch recent SEC filing summaries (10-K, 10-Q, 8-K) for a company.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "Stock ticker symbol"
                    },
                    "filing_type": {
                        "type": "string",
                        "enum": ["10-K", "10-Q", "8-K", "all"],
                        "default": "all"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Number of recent filings to retrieve",
                        "default": 3
                    }
                },
                "required": ["ticker"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "get_stock_data":
        return await _get_stock_data(arguments)
    elif name == "get_financial_statements":
        return await _get_financial_statements(arguments)
    elif name == "search_financial_news":
        return await _search_financial_news(arguments)
    elif name == "calculate_risk_metrics":
        return await _calculate_risk_metrics(arguments)
    elif name == "get_sec_filings":
        return await _get_sec_filings(arguments)
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def _get_stock_data(args: dict) -> list[TextContent]:
    ticker = args["ticker"]
    period = args.get("period", "6mo")

    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        hist = stock.history(period=period)

        result = {
            "ticker": ticker,
            "company_name": info.get("longName", "N/A"),
            "current_price": info.get("currentPrice", info.get("regularMarketPrice")),
            "market_cap": info.get("marketCap"),
            "pe_ratio": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE"),
            "dividend_yield": info.get("dividendYield"),
            "52_week_high": info.get("fiftyTwoWeekHigh"),
            "52_week_low": info.get("fiftyTwoWeekLow"),
            "50_day_avg": info.get("fiftyDayAverage"),
            "200_day_avg": info.get("twoHundredDayAverage"),
            "volume": info.get("volume"),
            "avg_volume": info.get("averageVolume"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "price_history_summary": {
                "start_price": round(hist["Close"].iloc[0], 2) if len(hist) > 0 else None,
                "end_price": round(hist["Close"].iloc[-1], 2) if len(hist) > 0 else None,
                "period_return": round(
                    ((hist["Close"].iloc[-1] - hist["Close"].iloc[0]) / hist["Close"].iloc[0]) * 100, 2
                ) if len(hist) > 0 else None,
                "period_high": round(hist["High"].max(), 2) if len(hist) > 0 else None,
                "period_low": round(hist["Low"].min(), 2) if len(hist) > 0 else None,
            }
        }
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]


async def _get_financial_statements(args: dict) -> list[TextContent]:
    ticker = args["ticker"]
    stmt_type = args["statement_type"]

    try:
        stock = yf.Ticker(ticker)

        if stmt_type == "income":
            df = stock.income_stmt
        elif stmt_type == "balance":
            df = stock.balance_sheet
        elif stmt_type == "cashflow":
            df = stock.cashflow
        else:
            return [TextContent(type="text", text="Invalid statement type")]

        result = df.iloc[:, :4].to_dict()
        result = {str(k): v for k, v in result.items()}

        return [TextContent(type="text", text=json.dumps(
            {"ticker": ticker, "statement_type": stmt_type, "data": result},
            indent=2, default=str
        ))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]


async def _search_financial_news(args: dict) -> list[TextContent]:
    query = args["query"]
    max_results = args.get("max_results", 5)

    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(query, max_results=max_results))

        news_items = []
        for r in results:
            news_items.append({
                "title": r.get("title"),
                "body": r.get("body"),
                "source": r.get("source"),
                "date": r.get("date"),
                "url": r.get("url")
            })

        return [TextContent(type="text", text=json.dumps(news_items, indent=2))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]


async def _calculate_risk_metrics(args: dict) -> list[TextContent]:
    ticker = args["ticker"]
    benchmark = args.get("benchmark", "SPY")
    period = args.get("period", "1y")

    try:
        import numpy as np

        stock = yf.Ticker(ticker)
        bench = yf.Ticker(benchmark)

        stock_hist = stock.history(period=period)
        bench_hist = bench.history(period=period)

        stock_returns = stock_hist["Close"].pct_change().dropna()
        bench_returns = bench_hist["Close"].pct_change().dropna()

        common_dates = stock_returns.index.intersection(bench_returns.index)
        stock_returns = stock_returns[common_dates]
        bench_returns = bench_returns[common_dates]

        volatility = stock_returns.std() * np.sqrt(252) * 100

        annual_return = stock_returns.mean() * 252
        sharpe = (annual_return - 0.05) / (stock_returns.std() * np.sqrt(252))

        covariance = np.cov(stock_returns, bench_returns)[0][1]
        bench_variance = bench_returns.var()
        beta = covariance / bench_variance

        cumulative = (1 + stock_returns).cumprod()
        rolling_max = cumulative.cummax()
        drawdown = (cumulative - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100

        var_95 = np.percentile(stock_returns, 5) * 100

        result = {
            "ticker": ticker,
            "benchmark": benchmark,
            "period": period,
            "annualized_volatility_pct": round(volatility, 2),
            "sharpe_ratio": round(sharpe, 2),
            "beta": round(beta, 2),
            "max_drawdown_pct": round(max_drawdown, 2),
            "value_at_risk_95_daily_pct": round(var_95, 2),
            "annualized_return_pct": round(annual_return * 100, 2),
            "trading_days_analyzed": len(stock_returns)
        }
        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]


async def _get_sec_filings(args: dict) -> list[TextContent]:
    ticker = args["ticker"]
    filing_type = args.get("filing_type", "all")
    count = args.get("count", 3)

    try:
        import httpx

        headers = {"User-Agent": "InvestmentResearch research@example.com"}

        async with httpx.AsyncClient() as client:
            tickers_resp = await client.get(
                "https://www.sec.gov/files/company_tickers.json",
                headers=headers
            )
            tickers_data = tickers_resp.json()

            cik = None
            for entry in tickers_data.values():
                if entry["ticker"].upper() == ticker.upper():
                    cik = str(entry["cik_str"]).zfill(10)
                    break

            if not cik:
                return [TextContent(type="text", text=json.dumps({"error": f"CIK not found for {ticker}"}))]

            filings_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
            filings_resp = await client.get(filings_url, headers=headers)
            filings_data = filings_resp.json()

            recent = filings_data.get("filings", {}).get("recent", {})
            forms = recent.get("form", [])
            dates = recent.get("filingDate", [])
            descriptions = recent.get("primaryDocDescription", [])
            accessions = recent.get("accessionNumber", [])

            results = []
            found = 0
            for i, form in enumerate(forms):
                if filing_type != "all" and form != filing_type:
                    continue
                if form in ["10-K", "10-Q", "8-K"]:
                    results.append({
                        "form": form,
                        "filing_date": dates[i] if i < len(dates) else "N/A",
                        "description": descriptions[i] if i < len(descriptions) else "N/A",
                        "accession": accessions[i] if i < len(accessions) else "N/A",
                        "url": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type={form}"
                    })
                    found += 1
                    if found >= count:
                        break

        return [TextContent(type="text", text=json.dumps(
            {"ticker": ticker, "filings": results}, indent=2
        ))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
