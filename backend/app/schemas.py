"""Pydantic schemas for SkillForge AI API contracts."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class ClientIntakeRequest(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=120)
    industry: str = Field(..., min_length=2, max_length=80)
    team_size: int = Field(..., ge=5, le=100000)
    maturity_level: Literal["Foundational", "Emerging", "Scaling", "Advanced"] = "Emerging"
    target_roles: list[str] = Field(..., min_length=1, max_length=8)
    primary_goals: list[str] = Field(default_factory=list, max_length=6)
    compliance_notes: str = Field(default="", max_length=600)
    duration_weeks: int = Field(default=6, ge=2, le=24)
    avg_hourly_cost_usd: float = Field(default=65.0, ge=10.0, le=500.0)


class AssetCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=140)
    asset_type: Literal["Prompt Pack", "Agent SOP", "Workflow Blueprint", "Evaluation Rubric", "Case Study"]
    role: str = Field(..., min_length=2, max_length=80)
    industry: str = Field(default="Cross-Industry", max_length=80)
    difficulty: Literal["Beginner", "Intermediate", "Advanced"] = "Intermediate"
    summary: str = Field(..., min_length=10, max_length=500)
    tags: list[str] = Field(default_factory=list, max_length=10)
    content: str = Field(..., min_length=20, max_length=12000)


class ProposalGenerateRequest(BaseModel):
    program_id: str | None = None
    client_name: str = Field(..., min_length=2, max_length=120)
    industry: str = Field(..., min_length=2, max_length=80)
    team_size: int = Field(..., ge=5, le=100000)
    target_roles: list[str] = Field(..., min_length=1, max_length=8)
    hours_saved_per_week: float = Field(default=3.5, ge=0.5, le=25.0)
    adoption_rate_pct: float = Field(default=72.0, ge=10.0, le=100.0)
    avg_hourly_cost_usd: float = Field(default=65.0, ge=10.0, le=500.0)
    program_cost_per_learner_usd: float = Field(default=420.0, ge=50.0, le=10000.0)
    executive_sponsor: str = Field(default="VP of Learning & Digital Transformation", max_length=120)


class QuestSubmissionRequest(BaseModel):
    quest_id: str
    learner_name: str = Field(default="Alex Sharma", min_length=2, max_length=80)
    learner_role: str = Field(default="Product Manager", min_length=2, max_length=80)
    submission: str = Field(..., min_length=20, max_length=6000)


class RagSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=400)
    top_k: int = Field(default=5, ge=1, le=15)
    source_filter: str | None = None


class PipelineRunResponse(BaseModel):
    run_id: str
    status: str
    bronze_records: int
    silver_records: int
    gold_tables: dict[str, int]
    quality_score_pct: float
    duration_ms: int
    lineage_steps: list[dict[str, Any]]


class ModelTrainRequest(BaseModel):
    learning_rate: float = Field(default=0.35, ge=0.05, le=2.0)
    epochs: int = Field(default=240, ge=40, le=800)
    l2_reg: float = Field(default=0.01, ge=0.0, le=1.0)
    decision_threshold: float = Field(default=0.45, ge=0.15, le=0.85)
    include_engineered: bool = True
    fn_loss_usd: float = Field(default=12000.0, ge=500.0, le=200000.0)
    fp_loss_usd: float = Field(default=1800.0, ge=100.0, le=50000.0)


class ApplicantScoreRequest(BaseModel):
    segment: str = Field(default="Retail Salaried", max_length=60)
    credit_score: int = Field(default=610, ge=300, le=850)
    debt_to_income: float = Field(default=0.52, ge=0.0, le=1.0)
    utilization_ratio: float = Field(default=0.82, ge=0.0, le=1.0)
    missed_payments_12m: int = Field(default=2, ge=0, le=10)
    annual_income_usd: float = Field(default=65000.0, ge=5000.0, le=2000000.0)
    loan_amount_usd: float = Field(default=48000.0, ge=500.0, le=1000000.0)
    tenure_months: int = Field(default=18, ge=1, le=360)

