"""FastAPI application for the Investment Research System."""

import uuid
from datetime import datetime
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from src.schemas.request import ResearchRequest
from src.schemas.response import ResearchResponse, ReportResponse
from src.workflow.graph import research_graph
from src.workflow.state import ResearchState


app = FastAPI(
    title="Multi-Agent Investment Research API",
    description="AI-powered investment research using CrewAI, LangGraph, and MCP",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store for research jobs
research_jobs: dict[str, dict] = {}


async def run_research(job_id: str, ticker: str, depth: str):
    """Background task to run the research workflow."""
    try:
        initial_state: ResearchState = {
            "ticker": ticker.upper(),
            "research_depth": depth,
            "status": "pending",
            "market_analysis": None,
            "risk_assessment": None,
            "news_analysis": None,
            "final_report": None,
            "agent_traces": [],
            "errors": []
        }

        final_state = research_graph.invoke(initial_state)

        research_jobs[job_id].update({
            "status": final_state["status"],
            "report": final_state.get("final_report"),
            "agent_traces": final_state.get("agent_traces", []),
            "errors": final_state.get("errors", []),
            "completed_at": datetime.now().isoformat()
        })

    except Exception as e:
        research_jobs[job_id].update({
            "status": "failed",
            "errors": [str(e)],
            "completed_at": datetime.now().isoformat()
        })


@app.post("/research", response_model=ResearchResponse)
async def create_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    """Submit a new research request."""
    job_id = str(uuid.uuid4())

    research_jobs[job_id] = {
        "job_id": job_id,
        "ticker": request.ticker.upper(),
        "status": "queued",
        "report": None,
        "agent_traces": [],
        "errors": [],
        "created_at": datetime.now().isoformat(),
        "completed_at": None
    }

    background_tasks.add_task(run_research, job_id, request.ticker, request.research_depth)

    return ResearchResponse(
        job_id=job_id,
        status="queued",
        message=f"Research for {request.ticker.upper()} has been queued."
    )


@app.get("/status/{job_id}", response_model=ReportResponse)
async def get_status(job_id: str):
    """Check research job status and get results."""
    if job_id not in research_jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = research_jobs[job_id]
    return ReportResponse(**job)


@app.get("/reports")
async def list_reports():
    """List all research reports."""
    return [
        {"job_id": k, "ticker": v["ticker"], "status": v["status"], "created_at": v["created_at"]}
        for k, v in research_jobs.items()
    ]


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}
