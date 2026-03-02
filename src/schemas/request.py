"""API request models."""

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    ticker: str = Field(description="Stock ticker symbol", examples=["AAPL", "MSFT"])
    research_depth: str = Field(
        default="standard",
        description="Research depth: quick, standard, or deep"
    )
