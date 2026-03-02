"""LangGraph workflow definition."""

from langgraph.graph import StateGraph, END
from src.workflow.state import ResearchState
from src.workflow.nodes import route_research, run_crew, format_output


def build_research_graph():
    """Build the LangGraph research workflow."""

    workflow = StateGraph(ResearchState)

    workflow.add_node("route", route_research)
    workflow.add_node("research", run_crew)
    workflow.add_node("format", format_output)

    workflow.set_entry_point("route")
    workflow.add_edge("route", "research")
    workflow.add_edge("research", "format")
    workflow.add_edge("format", END)

    return workflow.compile()


research_graph = build_research_graph()
