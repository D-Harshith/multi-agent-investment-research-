"""Tests for the LangGraph workflow."""

import pytest
from src.workflow.state import ResearchState
from src.workflow.nodes import route_research, format_output


class TestWorkflowNodes:
    def _make_state(self, ticker="AAPL", depth="standard") -> ResearchState:
        return {
            "ticker": ticker,
            "research_depth": depth,
            "status": "pending",
            "market_analysis": None,
            "risk_assessment": None,
            "news_analysis": None,
            "final_report": None,
            "agent_traces": [],
            "errors": []
        }

    def test_route_research(self):
        state = self._make_state()
        result = route_research(state)
        assert result["status"] == "in_progress"
        assert len(result["agent_traces"]) == 1
        assert result["agent_traces"][0]["agent"] == "router"

    def test_format_output_completed(self):
        state = self._make_state()
        state["status"] = "completed"
        state["final_report"] = "Some report content"
        result = format_output(state)
        assert len(result["agent_traces"]) == 1
        assert result["agent_traces"][0]["agent"] == "formatter"

    def test_format_output_failed(self):
        state = self._make_state()
        state["status"] = "failed"
        state["final_report"] = None
        result = format_output(state)
        assert len(result["agent_traces"]) == 0

    def test_state_structure(self):
        state = self._make_state("MSFT", "deep")
        assert state["ticker"] == "MSFT"
        assert state["research_depth"] == "deep"
        assert state["status"] == "pending"
        assert isinstance(state["agent_traces"], list)
        assert isinstance(state["errors"], list)
