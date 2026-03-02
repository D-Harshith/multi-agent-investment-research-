"""CrewAI tool wrappers for stock data operations."""

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import yfinance as yf
import numpy as np
import json


class StockDataInput(BaseModel):
    ticker: str = Field(description="Stock ticker symbol (e.g., AAPL)")
    period: str = Field(default="6mo", description="Data period: 1mo, 3mo, 6mo, 1y")


class StockDataTool(BaseTool):
    name: str = "Get Stock Data"
    description: str = (
        "Fetch current stock price, market cap, P/E ratio, 52-week range, "
        "and historical price summary for a given ticker."
    )
    args_schema: type[BaseModel] = StockDataInput

    def _run(self, ticker: str, period: str = "6mo") -> str:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period=period)

            result = {
                "ticker": ticker,
                "company": info.get("longName", "N/A"),
                "price": info.get("currentPrice", info.get("regularMarketPrice")),
                "market_cap": info.get("marketCap"),
                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "dividend_yield": info.get("dividendYield"),
                "52w_high": info.get("fiftyTwoWeekHigh"),
                "52w_low": info.get("fiftyTwoWeekLow"),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
            }

            if len(hist) > 0:
                result["period_return_pct"] = round(
                    ((hist["Close"].iloc[-1] - hist["Close"].iloc[0]) / hist["Close"].iloc[0]) * 100, 2
                )

            return json.dumps(result, indent=2, default=str)
        except Exception as e:
            return json.dumps({"error": str(e)})


class FinStmtInput(BaseModel):
    ticker: str = Field(description="Stock ticker symbol")
    statement_type: str = Field(
        default="income",
        description="Type: income, balance, or cashflow"
    )


class FinancialStatementsTool(BaseTool):
    name: str = "Get Financial Statements"
    description: str = "Fetch income statement, balance sheet, or cash flow statement."
    args_schema: type[BaseModel] = FinStmtInput

    def _run(self, ticker: str, statement_type: str = "income") -> str:
        try:
            stock = yf.Ticker(ticker)
            stmt_map = {
                "income": stock.income_stmt,
                "balance": stock.balance_sheet,
                "cashflow": stock.cashflow
            }
            df = stmt_map.get(statement_type)
            if df is None or df.empty:
                return json.dumps({"error": "No data available"})

            result = df.iloc[:, :4].to_dict()
            result = {str(k): v for k, v in result.items()}
            return json.dumps(result, indent=2, default=str)
        except Exception as e:
            return json.dumps({"error": str(e)})


class RiskInput(BaseModel):
    ticker: str = Field(description="Stock ticker symbol")
    benchmark: str = Field(default="SPY", description="Benchmark ticker")
    period: str = Field(default="1y", description="Analysis period")


class RiskMetricsTool(BaseTool):
    name: str = "Calculate Risk Metrics"
    description: str = (
        "Calculate volatility, Sharpe ratio, beta, max drawdown, "
        "and Value at Risk for a stock."
    )
    args_schema: type[BaseModel] = RiskInput

    def _run(self, ticker: str, benchmark: str = "SPY", period: str = "1y") -> str:
        try:
            stock_hist = yf.Ticker(ticker).history(period=period)
            bench_hist = yf.Ticker(benchmark).history(period=period)

            stock_ret = stock_hist["Close"].pct_change().dropna()
            bench_ret = bench_hist["Close"].pct_change().dropna()

            common = stock_ret.index.intersection(bench_ret.index)
            stock_ret = stock_ret[common]
            bench_ret = bench_ret[common]

            volatility = stock_ret.std() * np.sqrt(252) * 100
            annual_return = stock_ret.mean() * 252
            sharpe = (annual_return - 0.05) / (stock_ret.std() * np.sqrt(252))
            beta = np.cov(stock_ret, bench_ret)[0][1] / bench_ret.var()

            cumulative = (1 + stock_ret).cumprod()
            max_dd = ((cumulative - cumulative.cummax()) / cumulative.cummax()).min() * 100
            var_95 = np.percentile(stock_ret, 5) * 100

            return json.dumps({
                "ticker": ticker,
                "volatility_pct": round(volatility, 2),
                "sharpe_ratio": round(sharpe, 2),
                "beta": round(beta, 2),
                "max_drawdown_pct": round(max_dd, 2),
                "var_95_daily_pct": round(var_95, 2),
                "annual_return_pct": round(annual_return * 100, 2)
            }, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})
