"""Analysis schemas."""
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class CategoryScores(BaseModel):
    """Category scores schema."""

    visual_hierarchy: int = Field(..., ge=0, le=100)
    readability: int = Field(..., ge=0, le=100)
    chart_selection: int = Field(..., ge=0, le=100)
    data_context: int = Field(..., ge=0, le=100)
    color_scheme: int = Field(..., ge=0, le=100)
    cognitive_load: int = Field(..., ge=0, le=100)


class Recommendation(BaseModel):
    """Recommendation schema."""

    priority: str = Field(..., pattern="^(high|medium|low)$")
    category: str
    issue: str
    suggestion: str
    reasoning: str | None = None
    impact: str
    example_image: str | None = None


class AnalysisCreate(BaseModel):
    """Analysis creation schema."""

    dashboard_type: str | None = Field(
        None, pattern="^(revenue|p&l|cash_flow|budget|custom)$"
    )
    context: str | None = None
    target_audience: str | None = Field(None, pattern="^(executive|analyst|stakeholder)$")


class AnalysisResponse(BaseModel):
    """Analysis response schema."""

    analysis_id: UUID
    status: str
    estimated_time_seconds: int | None = None

    model_config = {"from_attributes": True}


class AnalysisResults(BaseModel):
    """Analysis results schema."""

    overall_score: int = Field(..., ge=0, le=100)
    category_scores: CategoryScores
    recommendations: list[Recommendation]
    similar_examples: list[dict[str, Any]] | None = None
    overall_assessment: str | None = None


class AnalysisDetail(BaseModel):
    """Detailed analysis schema."""

    analysis_id: UUID
    status: str
    image_url: str
    thumbnail_url: str | None = None
    dashboard_type: str | None = None
    context: str | None = None
    target_audience: str | None = None
    results: AnalysisResults | None = None
    created_at: datetime
    completed_at: datetime | None = None
    processing_time_ms: int | None = None
    model_version: str | None = None
    error_message: str | None = None

    model_config = {"from_attributes": True}


class AnalysisListItem(BaseModel):
    """Analysis list item schema."""

    analysis_id: UUID
    thumbnail_url: str | None
    overall_score: int | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisList(BaseModel):
    """Analysis list response schema."""

    items: list[AnalysisListItem]
    total: int
    page: int
    pages: int
