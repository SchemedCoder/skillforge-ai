"""FastAPI application entrypoint for SkillForge AI."""

from __future__ import annotations

import json
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .agents.orchestrator import (
    evaluate_quest_submission,
    generate_client_proposal,
    run_solution_orchestrator,
)
from .agents.rag import search_gold_corpus
from .config import DB_PATH, FRONTEND_DIST_DIR, settings
from .db import get_conn, init_schema, json_dumps
from .llm.provider import get_provider_status
from .pipeline.medallion import index_custom_asset_in_gold, run_medallion_pipeline
from .pipeline.model_lab import (
    get_latest_model_artifact,
    score_and_explain_applicant,
    train_and_evaluate_model,
)
from .schemas import (
    ApplicantScoreRequest,
    AssetCreateRequest,
    ClientIntakeRequest,
    ModelTrainRequest,
    PipelineRunResponse,
    ProposalGenerateRequest,
    QuestSubmissionRequest,
    RagSearchRequest,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_schema()
    with get_conn() as conn:
        count = conn.execute("SELECT COUNT(*) FROM gold_role_benchmarks").fetchone()[0]
    if count == 0:
        run_medallion_pipeline()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="End-to-end Enterprise GenAI & Agentic AI Learning Studio with Medallion Pipeline and Multi-Agent Pre-Sales Orchestrator.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "provider": get_provider_status(),
        "db_path": str(DB_PATH.name),
    }


@app.get("/api/overview")
def get_overview() -> dict[str, Any]:
    with get_conn() as conn:
        roles_count = conn.execute("SELECT COUNT(*) FROM gold_role_benchmarks").fetchone()[0]
        assets_count = conn.execute("SELECT COUNT(*) FROM learning_assets").fetchone()[0]
        programs_count = conn.execute("SELECT COUNT(*) FROM generated_programs").fetchone()[0]
        proposals_count = conn.execute("SELECT COUNT(*) FROM client_proposals").fetchone()[0]
        rag_count = conn.execute("SELECT COUNT(*) FROM gold_rag_corpus").fetchone()[0]
        radar_adopt = conn.execute(
            "SELECT COUNT(*) FROM gold_landscape_radar WHERE maturity_stage = 'Adopt'"
        ).fetchone()[0]
        avg_readiness = conn.execute(
            "SELECT COALESCE(AVG(ai_readiness_avg), 0) FROM gold_role_benchmarks"
        ).fetchone()[0]
        avg_hours = conn.execute(
            "SELECT COALESCE(AVG(est_hours_saved_weekly), 0) FROM gold_role_benchmarks"
        ).fetchone()[0]
        quests_count = conn.execute("SELECT COUNT(*) FROM gamified_quests").fetchone()[0]
        attempts_count = conn.execute("SELECT COUNT(*) FROM quest_attempts").fetchone()[0]
        latest_run = conn.execute(
            "SELECT * FROM pipeline_runs ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
        role_rows = conn.execute(
            "SELECT role_id, role_name, department, ai_readiness_avg, automation_potential_pct, est_hours_saved_weekly FROM gold_role_benchmarks ORDER BY automation_potential_pct DESC"
        ).fetchall()

    return {
        "provider": get_provider_status(),
        "metrics": {
            "roles_benchmarked": roles_count,
            "reusable_assets": assets_count,
            "programs_generated": programs_count,
            "proposals_generated": proposals_count,
            "rag_chunks_indexed": rag_count,
            "radar_adopt_signals": radar_adopt,
            "avg_readiness_score": round(float(avg_readiness), 1),
            "avg_hours_saved_weekly": round(float(avg_hours), 1),
            "gamified_quests": quests_count,
            "quest_submissions": attempts_count,
        },
        "role_snapshot": [dict(r) for r in role_rows],
        "latest_pipeline_run": (
            {
                "run_id": latest_run["run_id"],
                "quality_score_pct": latest_run["quality_score_pct"],
                "bronze_records": latest_run["bronze_records"],
                "silver_records": latest_run["silver_records"],
                "duration_ms": latest_run["duration_ms"],
                "created_at": latest_run["created_at"],
            }
            if latest_run
            else None
        ),
    }


@app.get("/api/roles")
def list_roles() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM gold_role_benchmarks ORDER BY role_name ASC").fetchall()
    result = []
    for row in rows:
        d = dict(row)
        d["priority_skills"] = json.loads(d.pop("priority_skills_json"))
        d["flagship_workflows"] = json.loads(d.pop("flagship_workflows_json"))
        d["recommended_tools"] = json.loads(d.pop("recommended_tools_json"))
        result.append(d)
    return result


@app.get("/api/radar")
def list_radar() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM gold_landscape_radar ORDER BY enterprise_impact_score DESC"
        ).fetchall()
    result = []
    for row in rows:
        d = dict(row)
        d["mapped_roles"] = json.loads(d.pop("mapped_roles_json"))
        result.append(d)
    return result


@app.post("/api/programs/generate")
def generate_program(req: ClientIntakeRequest) -> dict[str, Any]:
    return run_solution_orchestrator(req)


@app.get("/api/programs")
def list_programs() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM generated_programs ORDER BY created_at DESC LIMIT 20"
        ).fetchall()
    items = []
    for row in rows:
        items.append(
            {
                "program_id": row["program_id"],
                "client_name": row["client_name"],
                "industry": row["industry"],
                "team_size": row["team_size"],
                "maturity_level": row["maturity_level"],
                "target_roles": json.loads(row["target_roles_json"]),
                "duration_weeks": row["duration_weeks"],
                "provider_used": row["provider_used"],
                "created_at": row["created_at"],
                "output": json.loads(row["output_json"]),
            }
        )
    return items


@app.get("/api/assets")
def list_assets(
    asset_type: str | None = Query(default=None),
    role: str | None = Query(default=None),
    q: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if asset_type and asset_type != "All":
        clauses.append("asset_type = ?")
        params.append(asset_type)
    if role and role != "All":
        clauses.append("role = ?")
        params.append(role)
    if q and q.strip():
        like = f"%{q.strip()}%"
        clauses.append("(title LIKE ? OR summary LIKE ? OR tags_json LIKE ? OR content LIKE ?)")
        params.extend([like, like, like, like])

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with get_conn() as conn:
        rows = conn.execute(
            f"SELECT * FROM learning_assets {where} ORDER BY is_seeded ASC, usage_count DESC, created_at DESC",
            tuple(params),
        ).fetchall()

    result = []
    for row in rows:
        d = dict(row)
        d["tags"] = json.loads(d.pop("tags_json"))
        result.append(d)
    return result


@app.post("/api/assets", status_code=201)
def create_asset(req: AssetCreateRequest) -> dict[str, Any]:
    asset_id = f"custom-{uuid.uuid4().hex[:8]}"
    created_at = _utc_now()
    asset_record = {
        "asset_id": asset_id,
        "title": req.title.strip(),
        "asset_type": req.asset_type,
        "role": req.role.strip(),
        "industry": req.industry.strip(),
        "difficulty": req.difficulty,
        "summary": req.summary.strip(),
        "tags": [t.strip() for t in req.tags if t.strip()],
        "content": req.content.strip(),
        "usage_count": 0,
        "is_seeded": 0,
        "created_at": created_at,
    }
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO learning_assets (
                asset_id, title, asset_type, role, industry, difficulty,
                summary, tags_json, content, usage_count, is_seeded, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?)
            """,
            (
                asset_id,
                asset_record["title"],
                asset_record["asset_type"],
                asset_record["role"],
                asset_record["industry"],
                asset_record["difficulty"],
                asset_record["summary"],
                json_dumps(asset_record["tags"]),
                asset_record["content"],
                created_at,
            ),
        )
    index_custom_asset_in_gold(asset_record)
    return asset_record


@app.post("/api/assets/{asset_id}/use")
def increment_asset_usage(asset_id: str) -> dict[str, Any]:
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE learning_assets SET usage_count = usage_count + 1 WHERE asset_id = ?",
            (asset_id,),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Asset not found")
        row = conn.execute(
            "SELECT usage_count FROM learning_assets WHERE asset_id = ?", (asset_id,)
        ).fetchone()
    return {"asset_id": asset_id, "usage_count": row["usage_count"]}


@app.post("/api/proposals/generate")
def create_proposal(req: ProposalGenerateRequest) -> dict[str, Any]:
    return generate_client_proposal(req)


@app.get("/api/proposals")
def list_proposals() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM client_proposals ORDER BY created_at DESC LIMIT 15"
        ).fetchall()
    return [
        {
            "proposal_id": r["proposal_id"],
            "program_id": r["program_id"],
            "client_name": r["client_name"],
            "industry": r["industry"],
            "roi": json.loads(r["roi_json"]),
            "markdown_content": r["markdown_content"],
            "created_at": r["created_at"],
        }
        for r in rows
    ]


@app.get("/api/quests")
def list_quests() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM gamified_quests ORDER BY title ASC").fetchall()
    result = []
    for row in rows:
        d = dict(row)
        d["rubric"] = json.loads(d.pop("rubric_json"))
        result.append(d)
    return result


@app.post("/api/quests/submit")
def submit_quest(req: QuestSubmissionRequest) -> dict[str, Any]:
    try:
        return evaluate_quest_submission(req)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/leaderboard")
def get_leaderboard() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                learner_name,
                learner_role,
                SUM(xp_awarded) AS total_xp,
                COUNT(DISTINCT CASE WHEN passed = 1 THEN quest_id END) AS missions_passed,
                MAX(total_score) AS best_score,
                GROUP_CONCAT(DISTINCT badge_earned) AS badges_csv
            FROM quest_attempts
            GROUP BY learner_name, learner_role
            ORDER BY total_xp DESC, best_score DESC
            LIMIT 12
            """
        ).fetchall()
    board = []
    for idx, row in enumerate(rows, start=1):
        badges = [b for b in (row["badges_csv"] or "").split(",") if b]
        board.append(
            {
                "rank": idx,
                "learner_name": row["learner_name"],
                "learner_role": row["learner_role"],
                "total_xp": int(row["total_xp"]),
                "missions_passed": int(row["missions_passed"]),
                "best_score": int(row["best_score"]),
                "badges": badges,
            }
        )
    return board


@app.post("/api/pipeline/run", response_model=PipelineRunResponse)
def trigger_pipeline() -> dict[str, Any]:
    return run_medallion_pipeline()


@app.get("/api/pipeline/status")
def get_pipeline_status() -> dict[str, Any]:
    with get_conn() as conn:
        runs = conn.execute(
            "SELECT * FROM pipeline_runs ORDER BY created_at DESC LIMIT 8"
        ).fetchall()
        gold_counts = {
            "gold_role_benchmarks": conn.execute("SELECT COUNT(*) FROM gold_role_benchmarks").fetchone()[0],
            "gold_landscape_radar": conn.execute("SELECT COUNT(*) FROM gold_landscape_radar").fetchone()[0],
            "learning_assets": conn.execute("SELECT COUNT(*) FROM learning_assets").fetchone()[0],
            "gamified_quests": conn.execute("SELECT COUNT(*) FROM gamified_quests").fetchone()[0],
            "gold_rag_corpus": conn.execute("SELECT COUNT(*) FROM gold_rag_corpus").fetchone()[0],
            "gold_bfsi_features": conn.execute("SELECT COUNT(*) FROM gold_bfsi_features").fetchone()[0],
        }
    history = []
    for r in runs:
        history.append(
            {
                "run_id": r["run_id"],
                "status": r["status"],
                "bronze_records": r["bronze_records"],
                "silver_records": r["silver_records"],
                "gold_tables": json.loads(r["gold_tables_json"]),
                "quality_score_pct": r["quality_score_pct"],
                "duration_ms": r["duration_ms"],
                "lineage_steps": json.loads(r["lineage_json"]),
                "created_at": r["created_at"],
            }
        )
    return {
        "latest_run": history[0] if history else None,
        "history": history,
        "gold_counts": gold_counts,
    }


@app.post("/api/rag/search")
def rag_search(req: RagSearchRequest) -> dict[str, Any]:
    hits = search_gold_corpus(req.query, top_k=req.top_k, source_filter=req.source_filter)
    return {"query": req.query, "count": len(hits), "results": hits}


@app.get("/api/model/latest")
def model_latest() -> dict[str, Any]:
    return get_latest_model_artifact()


@app.post("/api/model/train")
def model_train(req: ModelTrainRequest) -> dict[str, Any]:
    return train_and_evaluate_model(
        learning_rate=req.learning_rate,
        epochs=req.epochs,
        l2_reg=req.l2_reg,
        decision_threshold=req.decision_threshold,
        include_engineered=req.include_engineered,
        fn_loss_usd=req.fn_loss_usd,
        fp_loss_usd=req.fp_loss_usd,
    )


@app.post("/api/model/score")
def model_score(req: ApplicantScoreRequest) -> dict[str, Any]:
    return score_and_explain_applicant(
        credit_score=req.credit_score,
        debt_to_income=req.debt_to_income,
        utilization_ratio=req.utilization_ratio,
        missed_payments_12m=req.missed_payments_12m,
        annual_income_usd=req.annual_income_usd,
        loan_amount_usd=req.loan_amount_usd,
        tenure_months=req.tenure_months,
        segment=req.segment,
    )


@app.get("/api/model/history")
def model_history() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT model_id, algorithm, include_engineered, roc_auc, f1, decision_threshold, created_at FROM bfsi_model_runs ORDER BY created_at DESC LIMIT 10"
        ).fetchall()
    return [dict(r) for r in rows]


# Serve built React frontend in production / Docker single-container mode
if FRONTEND_DIST_DIR.exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="static-assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API route not found")
        target = (FRONTEND_DIST_DIR / full_path).resolve()
        if full_path and target.exists() and target.is_file() and str(target).startswith(str(FRONTEND_DIST_DIR.resolve())):
            return FileResponse(str(target))
        index_file = FRONTEND_DIST_DIR / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        raise HTTPException(status_code=404, detail="Frontend build not found")
