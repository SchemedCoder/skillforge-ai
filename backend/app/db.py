"""SQLite Gold-layer database setup and helper utilities."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator

from .config import DB_PATH, GOLD_DIR


def ensure_db_parent() -> None:
    GOLD_DIR.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    ensure_db_parent()
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_schema() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS gold_role_benchmarks (
                role_id TEXT PRIMARY KEY,
                role_name TEXT NOT NULL,
                department TEXT NOT NULL,
                ai_readiness_avg REAL NOT NULL,
                automation_potential_pct REAL NOT NULL,
                est_hours_saved_weekly REAL NOT NULL,
                priority_skills_json TEXT NOT NULL,
                flagship_workflows_json TEXT NOT NULL,
                recommended_tools_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS gold_rag_corpus (
                chunk_id TEXT PRIMARY KEY,
                source_type TEXT NOT NULL,
                title TEXT NOT NULL,
                role_tag TEXT NOT NULL,
                industry_tag TEXT NOT NULL,
                body TEXT NOT NULL,
                keywords TEXT NOT NULL,
                quality_score REAL NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS gold_landscape_radar (
                trend_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                maturity_stage TEXT NOT NULL,
                enterprise_impact_score REAL NOT NULL,
                recommended_action TEXT NOT NULL,
                mapped_roles_json TEXT NOT NULL,
                curriculum_signal TEXT NOT NULL,
                source_date TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS learning_assets (
                asset_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                asset_type TEXT NOT NULL,
                role TEXT NOT NULL,
                industry TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                summary TEXT NOT NULL,
                tags_json TEXT NOT NULL,
                content TEXT NOT NULL,
                usage_count INTEGER NOT NULL DEFAULT 0,
                is_seeded INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS generated_programs (
                program_id TEXT PRIMARY KEY,
                client_name TEXT NOT NULL,
                industry TEXT NOT NULL,
                team_size INTEGER NOT NULL,
                maturity_level TEXT NOT NULL,
                target_roles_json TEXT NOT NULL,
                duration_weeks INTEGER NOT NULL,
                provider_used TEXT NOT NULL,
                intake_json TEXT NOT NULL,
                output_json TEXT NOT NULL,
                trace_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS client_proposals (
                proposal_id TEXT PRIMARY KEY,
                program_id TEXT,
                client_name TEXT NOT NULL,
                industry TEXT NOT NULL,
                roi_json TEXT NOT NULL,
                markdown_content TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS gamified_quests (
                quest_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                role TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                xp_reward INTEGER NOT NULL,
                scenario TEXT NOT NULL,
                objective TEXT NOT NULL,
                rubric_json TEXT NOT NULL,
                sample_hint TEXT NOT NULL,
                badge_name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS quest_attempts (
                attempt_id TEXT PRIMARY KEY,
                quest_id TEXT NOT NULL,
                learner_name TEXT NOT NULL,
                learner_role TEXT NOT NULL,
                submission TEXT NOT NULL,
                total_score INTEGER NOT NULL,
                passed INTEGER NOT NULL,
                xp_awarded INTEGER NOT NULL,
                badge_earned TEXT,
                feedback_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pipeline_runs (
                run_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                bronze_records INTEGER NOT NULL,
                silver_records INTEGER NOT NULL,
                gold_tables_json TEXT NOT NULL,
                quality_score_pct REAL NOT NULL,
                duration_ms INTEGER NOT NULL,
                lineage_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS gold_bfsi_features (
                app_id TEXT PRIMARY KEY,
                segment TEXT NOT NULL,
                region TEXT NOT NULL,
                annual_income_usd REAL NOT NULL,
                loan_amount_usd REAL NOT NULL,
                credit_score INTEGER NOT NULL,
                debt_to_income REAL NOT NULL,
                credit_score_risk REAL NOT NULL,
                utilization_ratio REAL NOT NULL,
                missed_payments_12m INTEGER NOT NULL,
                missed_payments_norm REAL NOT NULL,
                loan_to_income REAL NOT NULL,
                tenure_months INTEGER NOT NULL,
                thin_tenure_risk REAL NOT NULL,
                default_12m INTEGER NOT NULL,
                split TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS bfsi_model_runs (
                model_id TEXT PRIMARY KEY,
                algorithm TEXT NOT NULL,
                include_engineered INTEGER NOT NULL,
                roc_auc REAL NOT NULL,
                f1 REAL NOT NULL,
                decision_threshold REAL NOT NULL,
                artifact_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


def json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)
