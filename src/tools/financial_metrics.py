"""Derived financial metrics calculator."""

import yfinance as yf
import json


def calculate_valuation_metrics(ticker: str) -> dict:
    """Calculate additional valuation metrics beyond what yfinance provides directly."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        income = stock.income_stmt
        balance = stock.balance_sheet

        metrics = {
            "ticker": ticker,
            "pe_ratio": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE"),
            "peg_ratio": info.get("pegRatio"),
            "price_to_book": info.get("priceToBook"),
            "price_to_sales": info.get("priceToSalesTrailing12Months"),
            "ev_to_ebitda": info.get("enterpriseToEbitda"),
            "ev_to_revenue": info.get("enterpriseToRevenue"),
            "profit_margin": info.get("profitMargins"),
            "operating_margin": info.get("operatingMargins"),
            "roe": info.get("returnOnEquity"),
            "roa": info.get("returnOnAssets"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "free_cash_flow": info.get("freeCashflow"),
            "revenue_growth": info.get("revenueGrowth"),
            "earnings_growth": info.get("earningsGrowth"),
        }

        return metrics

    except Exception as e:
        return {"error": str(e)}


def get_peer_comparison(ticker: str, peers: list[str] = None) -> dict:
    """Compare key metrics against sector peers."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        if not peers:
            # fallback: just return the single stock metrics
            return {
                "ticker": ticker,
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "note": "No peers specified, returning single stock data",
                "metrics": calculate_valuation_metrics(ticker)
            }

        comparison = {"target": calculate_valuation_metrics(ticker), "peers": {}}
        for peer in peers[:5]:
            comparison["peers"][peer] = calculate_valuation_metrics(peer)

        return comparison

    except Exception as e:
        return {"error": str(e)}
