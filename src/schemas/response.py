"""API response models."""

from pydantic import BaseModel
from typing import Optional


class ResearchResponse(BaseModel):
    job_id: str
    status: str
    message: str


class ReportResponse(BaseModel):
    job_id: str
    ticker: str
    status: str
    report: Optional[str] = None
    agent_traces: list[dict] = []
    errors: list[str] = []
    created_at: str
    completed_at: Optional[str] = None
