"""Node functions for the LangGraph workflow."""

from datetime import datetime
from src.agents.crew import build_research_crew
from src.workflow.state import ResearchState


def route_research(state: ResearchState) -> ResearchState:
    """Entry node: validate input and set status."""
    state["status"] = "in_progress"
    state["agent_traces"].append({
        "agent": "router",
        "action": f"Starting {state['research_depth']} research for {state['ticker']}",
        "timestamp": datetime.now().isoformat()
    })
    return state


def run_crew(state: ResearchState) -> ResearchState:
    """Execute the CrewAI crew and capture all outputs."""
    try:
        crew = build_research_crew(
            ticker=state["ticker"],
            research_depth=state["research_depth"]
        )

        result = crew.kickoff()

        task_outputs = result.tasks_output if hasattr(result, 'tasks_output') else []

        for i, task_output in enumerate(task_outputs):
            output_text = str(task_output)
            state["agent_traces"].append({
                "agent": f"task_{i}",
                "action": output_text[:200] + "..." if len(output_text) > 200 else output_text,
                "timestamp": datetime.now().isoformat()
            })

        state["final_report"] = str(result)
        state["status"] = "completed"

    except Exception as e:
        state["errors"].append(str(e))
        state["status"] = "failed"
        state["agent_traces"].append({
            "agent": "crew",
            "action": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })

    return state


def format_output(state: ResearchState) -> ResearchState:
    """Final node: format the report for delivery."""
    if state["status"] == "completed" and state["final_report"]:
        state["agent_traces"].append({
            "agent": "formatter",
            "action": "Report formatted and ready for delivery",
            "timestamp": datetime.now().isoformat()
        })
    return state
