"""Medallion Data Pipeline: Bronze (raw) -> Silver (validated/deduped) -> Gold (analytics + RAG SQLite)."""

from __future__ import annotations

import json
import re
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..config import BRONZE_DIR, GOLD_DIR, SILVER_DIR
from ..db import get_conn, init_schema, json_dumps
from .model_lab import build_bfsi_loan_medallion, train_and_evaluate_model
from .seed_data import (
    RAW_GAMIFIED_QUESTS,
    RAW_LANDSCAPE_RADAR,
    RAW_LEARNING_ASSETS,
    RAW_ROLE_TAXONOMIES,
    SEEDED_LEADERBOARD_ATTEMPTS,
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _extract_keywords(text: str, limit: int = 18) -> str:
    stop = {
        "with", "from", "that", "this", "into", "your", "must", "only", "when",
        "they", "have", "will", "for", "and", "the", "are", "not", "all", "can",
        "use", "using", "each", "more", "over", "than", "their", "them", "about",
    }
    tokens = re.findall(r"[a-zA-Z0-9\-\+]{3,}", text.lower())
    seen: list[str] = []
    for tok in tokens:
        if tok in stop or tok in seen:
            continue
        seen.append(tok)
        if len(seen) >= limit:
            break
    return ", ".join(seen)


def _title_clean(value: str) -> str:
    return " ".join(value.strip().split())


def run_medallion_pipeline() -> dict[str, Any]:
    """Execute full Bronze -> Silver -> Gold pipeline and persist run lineage."""
    started = time.perf_counter()
    run_id = f"run-{uuid.uuid4().hex[:8]}"
    now = _utc_now()
    init_schema()

    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    GOLD_DIR.mkdir(parents=True, exist_ok=True)

    # 1. BRONZE: Persist raw source snapshots untouched as JSONL
    _write_jsonl(BRONZE_DIR / "role_taxonomies.jsonl", RAW_ROLE_TAXONOMIES)
    _write_jsonl(BRONZE_DIR / "landscape_radar.jsonl", RAW_LANDSCAPE_RADAR)
    _write_jsonl(BRONZE_DIR / "learning_assets.jsonl", RAW_LEARNING_ASSETS)
    _write_jsonl(BRONZE_DIR / "gamified_quests.jsonl", RAW_GAMIFIED_QUESTS)

    bronze_roles = _read_jsonl(BRONZE_DIR / "role_taxonomies.jsonl")
    bronze_radar = _read_jsonl(BRONZE_DIR / "landscape_radar.jsonl")
    bronze_assets = _read_jsonl(BRONZE_DIR / "learning_assets.jsonl")
    bronze_quests = _read_jsonl(BRONZE_DIR / "gamified_quests.jsonl")

    bronze_total = len(bronze_roles) + len(bronze_radar) + len(bronze_assets) + len(bronze_quests)

    # 2. SILVER: Clean, normalize casing, deduplicate by primary key, validate required fields
    rejected_count = 0
    deduped_count = 0

    silver_roles: list[dict[str, Any]] = []
    seen_role_ids: set[str] = set()
    for row in bronze_roles:
        rid = str(row.get("role_id", "")).strip()
        if not rid or not row.get("role_name"):
            rejected_count += 1
            continue
        if rid in seen_role_ids:
            deduped_count += 1
            continue
        seen_role_ids.add(rid)
        silver_roles.append(
            {
                "role_id": rid,
                "role_name": _title_clean(row["role_name"]),
                "department": _title_clean(row.get("department", "General")),
                "ai_readiness_avg": round(max(0.0, min(100.0, float(row.get("ai_readiness_avg", 50.0)))), 1),
                "automation_potential_pct": round(max(0.0, min(100.0, float(row.get("automation_potential_pct", 35.0)))), 1),
                "est_hours_saved_weekly": round(max(0.5, float(row.get("est_hours_saved_weekly", 3.0))), 2),
                "priority_skills": [s.strip() for s in row.get("priority_skills", []) if str(s).strip()],
                "flagship_workflows": [w.strip() for w in row.get("flagship_workflows", []) if str(w).strip()],
                "recommended_tools": [t.strip() for t in row.get("recommended_tools", []) if str(t).strip()],
                "updated_at": now,
            }
        )

    silver_radar: list[dict[str, Any]] = []
    seen_trend_ids: set[str] = set()
    for row in bronze_radar:
        tid = str(row.get("trend_id", "")).strip()
        if not tid or not row.get("title"):
            rejected_count += 1
            continue
        if tid in seen_trend_ids:
            deduped_count += 1
            continue
        seen_trend_ids.add(tid)
        silver_radar.append(
            {
                "trend_id": tid,
                "title": _title_clean(row["title"]),
                "category": _title_clean(row.get("category", "General")),
                "maturity_stage": _title_clean(row.get("maturity_stage", "Assess")),
                "enterprise_impact_score": round(max(0.0, min(10.0, float(row.get("enterprise_impact_score", 7.0)))), 1),
                "recommended_action": row.get("recommended_action", "").strip(),
                "mapped_roles": [r.strip() for r in row.get("mapped_roles", []) if str(r).strip()],
                "curriculum_signal": row.get("curriculum_signal", "").strip(),
                "source_date": row.get("source_date", now[:10]),
            }
        )

    silver_assets: list[dict[str, Any]] = []
    seen_asset_ids: set[str] = set()
    for row in bronze_assets:
        aid = str(row.get("asset_id", "")).strip()
        if not aid or not row.get("content"):
            rejected_count += 1
            continue
        if aid in seen_asset_ids:
            deduped_count += 1
            continue
        seen_asset_ids.add(aid)
        silver_assets.append(
            {
                "asset_id": aid,
                "title": _title_clean(row["title"]),
                "asset_type": _title_clean(row.get("asset_type", "Prompt Pack")),
                "role": _title_clean(row.get("role", "Cross-Functional")),
                "industry": _title_clean(row.get("industry", "Cross-Industry")),
                "difficulty": _title_clean(row.get("difficulty", "Intermediate")),
                "summary": row.get("summary", "").strip(),
                "tags": [t.strip() for t in row.get("tags", []) if str(t).strip()],
                "content": row["content"].strip(),
                "created_at": now,
            }
        )

    silver_quests: list[dict[str, Any]] = []
    for row in bronze_quests:
        if not row.get("quest_id") or not row.get("rubric"):
            rejected_count += 1
            continue
        silver_quests.append(row)

    _write_jsonl(SILVER_DIR / "role_taxonomies_clean.jsonl", silver_roles)
    _write_jsonl(SILVER_DIR / "landscape_radar_clean.jsonl", silver_radar)
    _write_jsonl(SILVER_DIR / "learning_assets_clean.jsonl", silver_assets)
    _write_jsonl(SILVER_DIR / "gamified_quests_clean.jsonl", silver_quests)

    silver_total = len(silver_roles) + len(silver_radar) + len(silver_assets) + len(silver_quests)
    quality_score_pct = round(
        ((silver_total) / max(1, bronze_total - deduped_count)) * 100.0, 1
    )

    # 3. GOLD: Build analytics tables + RAG-ready chunks in SQLite & export Gold KPI snapshot JSON
    gold_chunks: list[dict[str, Any]] = []
    for r in silver_roles:
        body = (
            f"Role: {r['role_name']} ({r['department']}). "
            f"Avg AI readiness: {r['ai_readiness_avg']}/100. "
            f"Automation potential: {r['automation_potential_pct']}%, est. {r['est_hours_saved_weekly']} hrs/week saved. "
            f"Priority skills: {'; '.join(r['priority_skills'])}. "
            f"Flagship agentic workflows: {'; '.join(r['flagship_workflows'])}. "
            f"Tools: {', '.join(r['recommended_tools'])}."
        )
        gold_chunks.append(
            {
                "chunk_id": f"chk-{r['role_id']}",
                "source_type": "role_benchmark",
                "title": f"{r['role_name']} AI Competency Benchmark",
                "role_tag": r["role_name"],
                "industry_tag": "Cross-Industry",
                "body": body,
                "keywords": _extract_keywords(body),
                "quality_score": 0.98,
                "updated_at": now,
            }
        )

    for t in silver_radar:
        body = (
            f"AI Trend: {t['title']} [{t['maturity_stage']}] ({t['category']}), "
            f"Impact Score: {t['enterprise_impact_score']}/10. "
            f"Curriculum Signal: {t['curriculum_signal']} "
            f"Recommended Action: {t['recommended_action']} "
            f"Mapped Roles: {', '.join(t['mapped_roles'])}."
        )
        gold_chunks.append(
            {
                "chunk_id": f"chk-{t['trend_id']}",
                "source_type": "landscape_radar",
                "title": t["title"],
                "role_tag": t["mapped_roles"][0] if t["mapped_roles"] else "Cross-Functional",
                "industry_tag": "Cross-Industry",
                "body": body,
                "keywords": _extract_keywords(body),
                "quality_score": 0.96,
                "updated_at": now,
            }
        )

    for a in silver_assets:
        body = (
            f"Reusable Asset ({a['asset_type']}): {a['title']} for {a['role']} ({a['industry']}, {a['difficulty']}). "
            f"{a['summary']} Tags: {', '.join(a['tags'])}. "
            f"Excerpt: {a['content'][:420].replace(chr(10), ' ')}"
        )
        gold_chunks.append(
            {
                "chunk_id": f"chk-{a['asset_id']}",
                "source_type": "learning_asset",
                "title": a["title"],
                "role_tag": a["role"],
                "industry_tag": a["industry"],
                "body": body,
                "keywords": _extract_keywords(body),
                "quality_score": 0.97,
                "updated_at": now,
            }
        )

    # Write Gold tables atomically
    with get_conn() as conn:
        for r in silver_roles:
            conn.execute(
                """
                INSERT INTO gold_role_benchmarks (
                    role_id, role_name, department, ai_readiness_avg,
                    automation_potential_pct, est_hours_saved_weekly,
                    priority_skills_json, flagship_workflows_json,
                    recommended_tools_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(role_id) DO UPDATE SET
                    role_name=excluded.role_name,
                    department=excluded.department,
                    ai_readiness_avg=excluded.ai_readiness_avg,
                    automation_potential_pct=excluded.automation_potential_pct,
                    est_hours_saved_weekly=excluded.est_hours_saved_weekly,
                    priority_skills_json=excluded.priority_skills_json,
                    flagship_workflows_json=excluded.flagship_workflows_json,
                    recommended_tools_json=excluded.recommended_tools_json,
                    updated_at=excluded.updated_at
                """,
                (
                    r["role_id"],
                    r["role_name"],
                    r["department"],
                    r["ai_readiness_avg"],
                    r["automation_potential_pct"],
                    r["est_hours_saved_weekly"],
                    json_dumps(r["priority_skills"]),
                    json_dumps(r["flagship_workflows"]),
                    json_dumps(r["recommended_tools"]),
                    r["updated_at"],
                ),
            )

        for t in silver_radar:
            conn.execute(
                """
                INSERT INTO gold_landscape_radar (
                    trend_id, title, category, maturity_stage,
                    enterprise_impact_score, recommended_action,
                    mapped_roles_json, curriculum_signal, source_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(trend_id) DO UPDATE SET
                    title=excluded.title,
                    category=excluded.category,
                    maturity_stage=excluded.maturity_stage,
                    enterprise_impact_score=excluded.enterprise_impact_score,
                    recommended_action=excluded.recommended_action,
                    mapped_roles_json=excluded.mapped_roles_json,
                    curriculum_signal=excluded.curriculum_signal,
                    source_date=excluded.source_date
                """,
                (
                    t["trend_id"],
                    t["title"],
                    t["category"],
                    t["maturity_stage"],
                    t["enterprise_impact_score"],
                    t["recommended_action"],
                    json_dumps(t["mapped_roles"]),
                    t["curriculum_signal"],
                    t["source_date"],
                ),
            )

        for a in silver_assets:
            conn.execute(
                """
                INSERT INTO learning_assets (
                    asset_id, title, asset_type, role, industry, difficulty,
                    summary, tags_json, content, usage_count, is_seeded, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 1, ?)
                ON CONFLICT(asset_id) DO UPDATE SET
                    title=excluded.title,
                    asset_type=excluded.asset_type,
                    role=excluded.role,
                    industry=excluded.industry,
                    difficulty=excluded.difficulty,
                    summary=excluded.summary,
                    tags_json=excluded.tags_json,
                    content=excluded.content
                """,
                (
                    a["asset_id"],
                    a["title"],
                    a["asset_type"],
                    a["role"],
                    a["industry"],
                    a["difficulty"],
                    a["summary"],
                    json_dumps(a["tags"]),
                    a["content"],
                    a["created_at"],
                ),
            )

        for q in silver_quests:
            conn.execute(
                """
                INSERT INTO gamified_quests (
                    quest_id, title, role, difficulty, xp_reward,
                    scenario, objective, rubric_json, sample_hint, badge_name
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(quest_id) DO UPDATE SET
                    title=excluded.title,
                    role=excluded.role,
                    difficulty=excluded.difficulty,
                    xp_reward=excluded.xp_reward,
                    scenario=excluded.scenario,
                    objective=excluded.objective,
                    rubric_json=excluded.rubric_json,
                    sample_hint=excluded.sample_hint,
                    badge_name=excluded.badge_name
                """,
                (
                    q["quest_id"],
                    q["title"],
                    q["role"],
                    q["difficulty"],
                    q["xp_reward"],
                    q["scenario"],
                    q["objective"],
                    json_dumps(q["rubric"]),
                    q["sample_hint"],
                    q["badge_name"],
                ),
            )

        # Refresh RAG corpus from curated Gold assets (keep user-added custom asset chunks too)
        conn.execute("DELETE FROM gold_rag_corpus WHERE chunk_id LIKE 'chk-role-%' OR chunk_id LIKE 'chk-trend-%' OR chunk_id LIKE 'chk-asset-%'")
        for c in gold_chunks:
            conn.execute(
                """
                INSERT INTO gold_rag_corpus (
                    chunk_id, source_type, title, role_tag, industry_tag,
                    body, keywords, quality_score, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(chunk_id) DO UPDATE SET
                    source_type=excluded.source_type,
                    title=excluded.title,
                    role_tag=excluded.role_tag,
                    industry_tag=excluded.industry_tag,
                    body=excluded.body,
                    keywords=excluded.keywords,
                    quality_score=excluded.quality_score,
                    updated_at=excluded.updated_at
                """,
                (
                    c["chunk_id"],
                    c["source_type"],
                    c["title"],
                    c["role_tag"],
                    c["industry_tag"],
                    c["body"],
                    c["keywords"],
                    c["quality_score"],
                    c["updated_at"],
                ),
            )

        # Seed initial leaderboard rows once so the arcade feels alive out-of-the-box
        for att in SEEDED_LEADERBOARD_ATTEMPTS:
            conn.execute(
                """
                INSERT OR IGNORE INTO quest_attempts (
                    attempt_id, quest_id, learner_name, learner_role,
                    submission, total_score, passed, xp_awarded,
                    badge_earned, feedback_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?)
                """,
                (
                    att["attempt_id"],
                    att["quest_id"],
                    att["learner_name"],
                    att["learner_role"],
                    "Pre-seeded benchmark cohort submission.",
                    att["total_score"],
                    att["xp_awarded"],
                    att["badge_earned"],
                    json_dumps({"summary": "Benchmark cohort top scorer."}),
                    now,
                ),
            )

    # Export Gold KPI summary JSON (mirrors what a BI layer / S3 / ADLS consumer reads)
    gold_summary = {
        "generated_at": now,
        "roles_count": len(silver_roles),
        "avg_readiness_score": round(
            sum(r["ai_readiness_avg"] for r in silver_roles) / max(1, len(silver_roles)), 1
        ),
        "avg_hours_saved_weekly": round(
            sum(r["est_hours_saved_weekly"] for r in silver_roles) / max(1, len(silver_roles)), 2
        ),
        "radar_adopt_count": sum(1 for t in silver_radar if t["maturity_stage"] == "Adopt"),
        "rag_corpus_chunks": len(gold_chunks),
    }
    (GOLD_DIR / "enterprise_kpis.json").write_text(
        json.dumps(gold_summary, indent=2), encoding="utf-8"
    )

    bfsi_stats = build_bfsi_loan_medallion()
    train_and_evaluate_model()

    duration_ms = int((time.perf_counter() - started) * 1000)
    gold_tables = {
        "gold_role_benchmarks": len(silver_roles),
        "gold_landscape_radar": len(silver_radar),
        "learning_assets": len(silver_assets),
        "gamified_quests": len(silver_quests),
        "gold_rag_corpus": len(gold_chunks),
        "gold_bfsi_features": bfsi_stats["gold_rows"],
    }

    lineage_steps = [
        {
            "layer": "Bronze",
            "status": "completed",
            "artifact": "data/bronze/*.jsonl",
            "records_in": bronze_total,
            "records_out": bronze_total,
            "checks": "Raw immutable snapshots ingested for taxonomies, radar trends, assets & quests.",
        },
        {
            "layer": "Silver",
            "status": "completed",
            "artifact": "data/silver/*_clean.jsonl",
            "records_in": bronze_total,
            "records_out": silver_total,
            "checks": f"Normalized casing, validated schemas, removed {deduped_count} duplicate(s), rejected {rejected_count} invalid row(s).",
        },
        {
            "layer": "Gold",
            "status": "completed",
            "artifact": "data/gold/skillforge_gold.db + enterprise_kpis.json",
            "records_in": silver_total,
            "records_out": sum(gold_tables.values()),
            "checks": "Populated analytics benchmarks, radar signals & BM25-ready RAG corpus chunks.",
        },
    ]

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO pipeline_runs (
                run_id, status, bronze_records, silver_records,
                gold_tables_json, quality_score_pct, duration_ms,
                lineage_json, created_at
            ) VALUES (?, 'success', ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                bronze_total,
                silver_total,
                json_dumps(gold_tables),
                quality_score_pct,
                duration_ms,
                json_dumps(lineage_steps),
                now,
            ),
        )

    return {
        "run_id": run_id,
        "status": "success",
        "bronze_records": bronze_total,
        "silver_records": silver_total,
        "gold_tables": gold_tables,
        "quality_score_pct": quality_score_pct,
        "duration_ms": duration_ms,
        "lineage_steps": lineage_steps,
    }


def index_custom_asset_in_gold(asset: dict[str, Any]) -> None:
    """Incrementally push a newly created reusable learning asset into the Gold RAG corpus."""
    now = _utc_now()
    body = (
        f"Reusable Asset ({asset['asset_type']}): {asset['title']} for {asset['role']} ({asset['industry']}, {asset['difficulty']}). "
        f"{asset['summary']} Tags: {', '.join(asset.get('tags', []))}. "
        f"Excerpt: {asset['content'][:420].replace(chr(10), ' ')}"
    )
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO gold_rag_corpus (
                chunk_id, source_type, title, role_tag, industry_tag,
                body, keywords, quality_score, updated_at
            ) VALUES (?, 'learning_asset', ?, ?, ?, ?, ?, 0.95, ?)
            ON CONFLICT(chunk_id) DO UPDATE SET
                title=excluded.title,
                role_tag=excluded.role_tag,
                industry_tag=excluded.industry_tag,
                body=excluded.body,
                keywords=excluded.keywords,
                updated_at=excluded.updated_at
            """,
            (
                f"chk-custom-{asset['asset_id']}",
                asset["title"],
                asset["role"],
                asset["industry"],
                body,
                _extract_keywords(body),
                now,
            ),
        )
