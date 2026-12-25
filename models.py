"""Structured outputs passed between the agents."""
from pydantic import BaseModel, Field


class SearchPlan(BaseModel):
    queries: list[str] = Field(description="3 to 5 search queries for product pages")


class Assessment(BaseModel):
    product_id: int
    spec_score: float = Field(ge=0, le=10, description="How well the specs fit, 0-10")
    meets_requirements: bool = Field(description="True only if EVERY required spec is confirmed")
    pros: list[str]
    cons: list[str]


class Analysis(BaseModel):
    assessments: list[Assessment]


class ReportText(BaseModel):
    executive_summary: str
    recommendation: str
    risks_and_next_steps: list[str]
