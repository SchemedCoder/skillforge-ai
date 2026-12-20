"""End-to-end tests for SkillForge AI medallion pipeline, RAG, agents, and API."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    data_dir = tmp_path / "data"
    monkeypatch.setenv("SKILLFORGE_DATA_DIR", str(data_dir))
    monkeypatch.setenv("SKILLFORGE_DB_PATH", str(data_dir / "gold" / "test_gold.db"))
    monkeypatch.setenv("LLM_PROVIDER", "mock")

    # Reload config & dependent modules cleanly with isolated temp DB
    import importlib
    from app import config, db
    from app.pipeline import model_lab, medallion
    from app.agents import rag, orchestrator
    from app import main

    importlib.reload(config)
    importlib.reload(db)
    importlib.reload(model_lab)
    importlib.reload(medallion)
    importlib.reload(rag)
    importlib.reload(orchestrator)
    importlib.reload(main)

    with TestClient(main.app) as test_client:
        yield test_client


def test_pipeline_deduplicates_bronze_and_builds_gold(client: TestClient):
    res = client.post("/api/pipeline/run")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "success"
    # Seed has 1 intentional duplicate role row, so silver < bronze
    assert body["silver_records"] == body["bronze_records"] - 1
    assert body["quality_score_pct"] == 100.0
    assert body["gold_tables"]["gold_role_benchmarks"] == 9
    assert body["gold_tables"]["gold_bfsi_features"] == 600
    assert body["gold_tables"]["gold_rag_corpus"] > 15


def test_overview_and_rag_search(client: TestClient):
    ov = client.get("/api/overview")
    assert ov.status_code == 200
    metrics = ov.json()["metrics"]
    assert metrics["roles_benchmarked"] == 9
    assert metrics["reusable_assets"] >= 11

    rag_res = client.post("/api/rag/search", json={"query": "variance commentary citation finance", "top_k": 3})
    assert rag_res.status_code == 200
    hits = rag_res.json()["results"]
    assert len(hits) >= 1
    assert any("Variance" in h["title"] or "Finance" in h["title"] for h in hits)


def test_bfsi_model_lab_train_and_explain(client: TestClient):
    train_res = client.post(
        "/api/model/train",
        json={
            "learning_rate": 0.35,
            "epochs": 200,
            "l2_reg": 0.01,
            "decision_threshold": 0.45,
            "include_engineered": True,
            "fn_loss_usd": 12000,
            "fp_loss_usd": 1800,
        },
    )
    assert train_res.status_code == 200
    model = train_res.json()
    assert model["dataset"]["total_rows"] == 600
    assert model["metrics"]["roc_auc"] > 0.72
    assert len(model["feature_importance"]) == 6
    assert len(model["threshold_sweep"]) == 5

    score_res = client.post(
        "/api/model/score",
        json={
            "segment": "MSME Working Capital",
            "credit_score": 565,
            "debt_to_income": 0.61,
            "utilization_ratio": 0.89,
            "missed_payments_12m": 3,
            "annual_income_usd": 58000,
            "loan_amount_usd": 72000,
            "tenure_months": 12,
        },
    )
    assert score_res.status_code == 200
    pred = score_res.json()
    assert pred["pd_probability"] > 0.55
    assert "Probability of Default" in pred["explanation_memo"]
    assert len(pred["contributions"]) == 6


def test_multi_agent_program_and_proposal_flow(client: TestClient):
    intake = {
        "client_name": "Meridian FinServe",
        "industry": "BFSI",
        "team_size": 120,
        "maturity_level": "Emerging",
        "target_roles": ["Finance Analyst", "Software Engineer"],
        "primary_goals": ["Automate variance commentary", "Build governed RAG pipelines"],
        "compliance_notes": "Strict PII masking and Controller approval gate",
        "duration_weeks": 6,
        "avg_hourly_cost_usd": 75.0,
    }
    prog_res = client.post("/api/programs/generate", json=intake)
    assert prog_res.status_code == 200
    prog = prog_res.json()
    assert len(prog["agent_trace"]) == 4
    assert len(prog["curriculum_weeks"]) == 6
    assert len(prog["gold_citations"]) >= 1
    assert prog["roi_projection"]["annual_value_usd"] > 0

    prop_res = client.post(
        "/api/proposals/generate",
        json={
            "program_id": prog["program_id"],
            "client_name": "Meridian FinServe",
            "industry": "BFSI",
            "team_size": 120,
            "target_roles": ["Finance Analyst", "Software Engineer"],
            "hours_saved_per_week": 4.0,
            "adoption_rate_pct": 75.0,
            "avg_hourly_cost_usd": 75.0,
            "program_cost_per_learner_usd": 420.0,
        },
    )
    assert prop_res.status_code == 200
    prop = prop_res.json()
    assert "Executive Proposal" in prop["markdown_content"]
    assert prop["roi"]["roi_pct"] > 0


def test_create_custom_asset_indexes_into_rag(client: TestClient):
    create_res = client.post(
        "/api/assets",
        json={
            "title": "Supply Chain Cold-Start Triage Blueprint",
            "asset_type": "Workflow Blueprint",
            "role": "Operations Manager",
            "industry": "Logistics",
            "difficulty": "Intermediate",
            "summary": "Agentic triage SOP for cold-chain temperature excursion alerts.",
            "tags": ["ColdChain", "Operations", "HITL"],
            "content": "Step 1: Detect excursion threshold. Step 2: Escalate shipment ID to ops supervisor.",
        },
    )
    assert create_res.status_code == 201
    rag_res = client.post("/api/rag/search", json={"query": "cold-chain temperature excursion", "top_k": 3})
    assert any("Cold-Start" in r["title"] for r in rag_res.json()["results"])


def test_gamified_quest_evaluation_and_leaderboard(client: TestClient):
    sub_res = client.post(
        "/api/quests/submit",
        json={
            "quest_id": "quest-swe-medallion",
            "learner_name": "Aarav Mehta",
            "learner_role": "Software Engineer",
            "submission": (
                "Separate raw ingestion into Bronze JSONL, clean and dedupe with PII masking and effective_date "
                "schema metadata in Silver, then publish curated Gold hybrid BM25 + vector RAG index with citations. "
                "Add automated eval tests measuring recall, faithfulness, latency, and cost trace monitoring."
            ),
        },
    )
    assert sub_res.status_code == 200
    result = sub_res.json()
    assert result["passed"] is True
    assert result["total_score"] >= 80
    assert result["badge_earned"] == "Medallion Architect"

    lb = client.get("/api/leaderboard").json()
    assert any(row["learner_name"] == "Aarav Mehta" for row in lb)
