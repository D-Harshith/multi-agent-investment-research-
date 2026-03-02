"""Tests for the financial data tools."""

import json
import pytest
from src.tools.stock_data import StockDataTool, FinancialStatementsTool, RiskMetricsTool
from src.tools.news_search import NewsSearchTool


class TestStockDataTool:
    def setup_method(self):
        self.tool = StockDataTool()

    def test_valid_ticker(self):
        result = self.tool._run("AAPL")
        data = json.loads(result)
        assert "ticker" in data
        assert data["ticker"] == "AAPL"
        assert "price" in data or "error" in data

    def test_invalid_ticker(self):
        result = self.tool._run("INVALIDTICKER999")
        data = json.loads(result)
        # should still return something, either empty data or error
        assert isinstance(data, dict)

    def test_custom_period(self):
        result = self.tool._run("MSFT", period="1mo")
        data = json.loads(result)
        assert isinstance(data, dict)


class TestFinancialStatementsTool:
    def setup_method(self):
        self.tool = FinancialStatementsTool()

    def test_income_statement(self):
        result = self.tool._run("AAPL", statement_type="income")
        data = json.loads(result)
        assert isinstance(data, dict)

    def test_balance_sheet(self):
        result = self.tool._run("AAPL", statement_type="balance")
        data = json.loads(result)
        assert isinstance(data, dict)

    def test_cashflow(self):
        result = self.tool._run("AAPL", statement_type="cashflow")
        data = json.loads(result)
        assert isinstance(data, dict)


class TestRiskMetricsTool:
    def setup_method(self):
        self.tool = RiskMetricsTool()

    def test_risk_metrics(self):
        result = self.tool._run("AAPL")
        data = json.loads(result)
        assert isinstance(data, dict)
        if "error" not in data:
            assert "volatility_pct" in data
            assert "sharpe_ratio" in data
            assert "beta" in data

    def test_custom_benchmark(self):
        result = self.tool._run("GOOGL", benchmark="QQQ")
        data = json.loads(result)
        assert isinstance(data, dict)


class TestNewsSearchTool:
    def setup_method(self):
        self.tool = NewsSearchTool()

    def test_news_search(self):
        result = self.tool._run("Apple stock earnings")
        data = json.loads(result)
        assert isinstance(data, list) or "error" in (data if isinstance(data, dict) else {})

    def test_limited_results(self):
        result = self.tool._run("Tesla", max_results=2)
        data = json.loads(result)
        if isinstance(data, list):
            assert len(data) <= 2
