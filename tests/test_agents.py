"""Tests for CrewAI agent creation."""

import pytest
from crewai import Agent
from src.agents.market_analyst import create_market_analyst
from src.agents.risk_assessor import create_risk_assessor
from src.agents.news_agent import create_news_agent
from src.agents.report_generator import create_report_generator
from src.agents.crew import build_research_crew


class TestAgentCreation:
    def test_market_analyst_creation(self):
        agent = create_market_analyst()
        assert isinstance(agent, Agent)
        assert agent.role == "Senior Market Analyst"
        assert len(agent.tools) == 2

    def test_risk_assessor_creation(self):
        agent = create_risk_assessor()
        assert isinstance(agent, Agent)
        assert agent.role == "Quantitative Risk Analyst"
        assert len(agent.tools) == 1

    def test_news_agent_creation(self):
        agent = create_news_agent()
        assert isinstance(agent, Agent)
        assert agent.role == "Financial News Analyst"
        assert len(agent.tools) == 1

    def test_report_generator_creation(self):
        agent = create_report_generator()
        assert isinstance(agent, Agent)
        assert agent.role == "Chief Investment Strategist"
        assert len(agent.tools) == 0


class TestCrewBuilding:
    def test_standard_crew(self):
        crew = build_research_crew("AAPL", "standard")
        assert len(crew.agents) == 4
        assert len(crew.tasks) == 4

    def test_quick_crew(self):
        crew = build_research_crew("AAPL", "quick")
        assert len(crew.agents) == 2
        assert len(crew.tasks) == 2

    def test_deep_crew(self):
        crew = build_research_crew("AAPL", "deep")
        assert len(crew.agents) == 4
        assert len(crew.tasks) == 4
