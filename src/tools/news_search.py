"""CrewAI tool wrapper for news search."""

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from duckduckgo_search import DDGS
import json


class NewsInput(BaseModel):
    query: str = Field(description="Search query for financial news")
    max_results: int = Field(default=5, description="Number of results (1-10)")


class NewsSearchTool(BaseTool):
    name: str = "Search Financial News"
    description: str = (
        "Search for recent financial news, earnings reports, analyst opinions, "
        "and market developments about a company or topic."
    )
    args_schema: type[BaseModel] = NewsInput

    def _run(self, query: str, max_results: int = 5) -> str:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.news(query, max_results=max_results))

            items = [{
                "title": r.get("title"),
                "body": r.get("body"),
                "source": r.get("source"),
                "date": r.get("date"),
                "url": r.get("url")
            } for r in results]

            return json.dumps(items, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})
