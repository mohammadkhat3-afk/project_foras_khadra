from typing import List, Literal
from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=60, max_length=12000, description="Long opportunity description")
    language: Literal["ar", "en"] = Field("ar", description="Preferred output language")

    @field_validator("text")
    @classmethod
    def clean_text(cls, value: str) -> str:
        normalized = " ".join(value.strip().split())
        if len(normalized) < 60:
            raise ValueError("Please provide a longer opportunity description.")
        return normalized


class AnalysisResult(BaseModel):
    summary: str
    opportunity_type: str
    tags: List[str]
    target_audience: str
    country_or_region: str
    deadline: str
    eligibility: List[str]
    benefits: List[str]
    required_actions: List[str]
    green_relevance: str
    confidence: float = Field(..., ge=0, le=1)
    ai_provider: str


class HealthResponse(BaseModel):
    status: str
    ai_configured: bool
    provider: str
