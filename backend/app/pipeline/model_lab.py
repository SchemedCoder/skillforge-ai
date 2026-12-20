"""BFSI Credit Risk Model Building Lab: Bronze -> Silver -> Gold Features -> L2 Logistic Regression -> GenAI Explainability.

Pure-Python implementation (zero heavy ML binary bloat) so it runs identically locally,
in minimal Docker images, Azure Container Apps, and AWS App Runner.
"""

from __future__ import annotations

import json
import math
import random
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..config import BRONZE_DIR, GOLD_DIR, SILVER_DIR
from ..db import get_conn, init_schema, json_dumps
from ..llm.provider import complete_text


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sigmoid(z: float) -> float:
    if z >= 0:
        ez = math.exp(-min(z, 35.0))
        return 1.0 / (1.0 + ez)
    ez = math.exp(max(z, -35.0))
    return ez / (1.0 + ez)


FEATURE_DEFS: list[dict[str, Any]] = [
    {"key": "debt_to_income", "label": "Debt-to-Income Ratio (DTI)", "kind": "ratio"},
    {"key": "credit_score_risk", "label": "Credit Score Risk (1 - score/850)", "kind": "ratio"},
    {"key": "utilization_ratio", "label": "Credit Utilization Ratio", "kind": "ratio"},
    {"key": "missed_payments_norm", "label": "Missed Payments (12m, scaled)", "kind": "count"},
    {"key": "loan_to_income", "label": "Loan-to-Income Ratio (engineered)", "kind": "engineered"},
    {"key": "thin_tenure_risk", "label": "Short Account Tenure Risk (engineered)", "kind": "engineered"},
]

FEATURE_KEYS = [f["key"] for f in FEATURE_DEFS]


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def build_bfsi_loan_medallion(n_rows: int = 600, seed: int = 42) -> dict[str, Any]:
    """Generate deterministic Bronze raw BFSI applications, clean into Silver, engineer Gold features."""
    init_schema()
    rng = random.Random(seed)
    segments = ["Retail Salaried", "MSME Working Capital", "Auto & Mobility", "Credit Card Line"]
    regions = ["West", "South", "North", "East"]
    now = _utc_now()

    raw_rows: list[dict[str, Any]] = []
    for i in range(n_rows):
        app_id = f"LN-{10000 + i}"
        income = round(rng.uniform(28000, 185000), 2)
        credit_score = int(max(430, min(840, rng.gauss(668, 78))))
        dti = round(max(0.06, min(0.88, rng.gauss(0.36, 0.14))), 3)
        utilization = round(max(0.04, min(0.99, rng.gauss(0.49, 0.22))), 3)
        missed = int(max(0, min(6, rng.expovariate(1.65))))
        tenure = int(max(3, min(180, rng.gauss(54, 34))))
        loan_amt = round(income * rng.uniform(0.18, 2.2), 2)

        # True latent default risk log-odds (realistic BFSI risk signal with noise)
        z = (
            -2.45
            + 3.15 * dti
            + 2.65 * (1.0 - credit_score / 850.0) * 3.0
            + 1.95 * utilization
            + 0.72 * missed
            + 0.52 * (loan_amt / max(1.0, income))
            + 0.45 * (1.0 - min(tenure, 120) / 120.0)
            + rng.gauss(0, 0.55)
            - 1.85
        )
        default_flag = 1 if rng.random() < _sigmoid(z) else 0

        # Inject a handful of raw nulls / messy casing to show Silver cleaning
        raw_rows.append(
            {
                "app_id": app_id,
                "segment": rng.choice(segments).lower() if i % 17 == 0 else rng.choice(segments),
                "region": rng.choice(regions),
                "annual_income_usd": None if i % 43 == 0 else income,
                "credit_score": credit_score,
                "debt_to_income": dti,
                "utilization_ratio": utilization,
                "missed_payments_12m": missed,
                "tenure_months": tenure,
                "loan_amount_usd": loan_amt,
                "default_12m": default_flag,
            }
        )

    # Inject 3 duplicate raw rows to showcase Silver dedupe
    raw_rows.extend(raw_rows[:3])
    _write_jsonl(BRONZE_DIR / "bfsi_loans_raw.jsonl", raw_rows)

    # SILVER: dedupe, normalize segment casing, impute missing incomes with median
    valid_incomes = sorted(r["annual_income_usd"] for r in raw_rows if r["annual_income_usd"] is not None)
    median_income = valid_incomes[len(valid_incomes) // 2]

    seen: set[str] = set()
    silver_rows: list[dict[str, Any]] = []
    deduped = 0
    imputed = 0
    for r in raw_rows:
        aid = r["app_id"]
        if aid in seen:
            deduped += 1
            continue
        seen.add(aid)
        income = r["annual_income_usd"]
        if income is None:
            income = median_income
            imputed += 1
        silver_rows.append(
            {
                "app_id": aid,
                "segment": " ".join(w.capitalize() for w in str(r["segment"]).strip().split()),
                "region": r["region"],
                "annual_income_usd": round(float(income), 2),
                "credit_score": int(max(300, min(850, r["credit_score"]))),
                "debt_to_income": round(max(0.0, min(1.0, float(r["debt_to_income"]))), 3),
                "utilization_ratio": round(max(0.0, min(1.0, float(r["utilization_ratio"]))), 3),
                "missed_payments_12m": int(max(0, r["missed_payments_12m"])),
                "tenure_months": int(max(1, r["tenure_months"])),
                "loan_amount_usd": round(float(r["loan_amount_usd"]), 2),
                "default_12m": int(r["default_12m"]),
            }
        )
    _write_jsonl(SILVER_DIR / "bfsi_loans_clean.jsonl", silver_rows)

    # GOLD: deterministic feature engineering + stratified-order train/test split tag
    gold_rows: list[dict[str, Any]] = []
    for idx, r in enumerate(silver_rows):
        split = "test" if idx % 4 == 0 else "train"
        lti = min(3.0, r["loan_amount_usd"] / max(1.0, r["annual_income_usd"]))
        gold_rows.append(
            {
                "app_id": r["app_id"],
                "segment": r["segment"],
                "region": r["region"],
                "annual_income_usd": r["annual_income_usd"],
                "loan_amount_usd": r["loan_amount_usd"],
                "credit_score": r["credit_score"],
                "debt_to_income": r["debt_to_income"],
                "credit_score_risk": round(1.0 - (r["credit_score"] / 850.0), 4),
                "utilization_ratio": r["utilization_ratio"],
                "missed_payments_12m": r["missed_payments_12m"],
                "missed_payments_norm": round(min(1.0, r["missed_payments_12m"] / 5.0), 4),
                "loan_to_income": round(lti / 3.0, 4),
                "tenure_months": r["tenure_months"],
                "thin_tenure_risk": round(1.0 - min(r["tenure_months"], 120) / 120.0, 4),
                "default_12m": r["default_12m"],
                "split": split,
                "updated_at": now,
            }
        )

    with get_conn() as conn:
        conn.execute("DELETE FROM gold_bfsi_features")
        conn.executemany(
            """
            INSERT INTO gold_bfsi_features (
                app_id, segment, region, annual_income_usd, loan_amount_usd,
                credit_score, debt_to_income, credit_score_risk, utilization_ratio,
                missed_payments_12m, missed_payments_norm, loan_to_income,
                tenure_months, thin_tenure_risk, default_12m, split, updated_at
            ) VALUES (
                :app_id, :segment, :region, :annual_income_usd, :loan_amount_usd,
                :credit_score, :debt_to_income, :credit_score_risk, :utilization_ratio,
                :missed_payments_12m, :missed_payments_norm, :loan_to_income,
                :tenure_months, :thin_tenure_risk, :default_12m, :split, :updated_at
            )
            """,
            gold_rows,
        )

    default_rate = round(
        (sum(r["default_12m"] for r in gold_rows) / max(1, len(gold_rows))) * 100.0, 1
    )
    return {
        "bronze_rows": len(raw_rows),
        "silver_rows": len(silver_rows),
        "gold_rows": len(gold_rows),
        "deduped": deduped,
        "imputed_incomes": imputed,
        "default_rate_pct": default_rate,
    }


def _compute_roc_auc(y_true: list[int], y_prob: list[float]) -> float:
    pairs = sorted(zip(y_prob, y_true), key=lambda p: p[0], reverse=True)
    pos = sum(y_true)
    neg = len(y_true) - pos
    if pos == 0 or neg == 0:
        return 0.5
    tp = 0
    fp = 0
    prev_fp = 0.0
    prev_tp = 0.0
    auc = 0.0
    for _, label in pairs:
        if label == 1:
            tp += 1
        else:
            fp += 1
        auc += (fp - prev_fp) * ((tp + prev_tp) / 2.0)
        prev_fp = fp
        prev_tp = tp
    return round(auc / (pos * neg), 4)


def _evaluate_threshold(
    y_true: list[int],
    y_prob: list[float],
    threshold: float,
    fn_loss_usd: float,
    fp_loss_usd: float,
) -> dict[str, Any]:
    tp = fp = tn = fn = 0
    for yt, yp in zip(y_true, y_prob):
        pred = 1 if yp >= threshold else 0
        if yt == 1 and pred == 1:
            tp += 1
        elif yt == 0 and pred == 1:
            fp += 1
        elif yt == 0 and pred == 0:
            tn += 1
        else:
            fn += 1

    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    f1 = (2 * precision * recall) / max(1e-9, precision + recall)
    acc = (tp + tn) / max(1, len(y_true))
    total_cost = fn * fn_loss_usd + fp * fp_loss_usd
    baseline_all_approve_cost = (tp + fn) * fn_loss_usd
    savings_vs_baseline = baseline_all_approve_cost - total_cost

    return {
        "threshold": round(threshold, 2),
        "accuracy": round(acc, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "expected_fn_loss_usd": round(fn * fn_loss_usd),
        "expected_fp_loss_usd": round(fp * fp_loss_usd),
        "total_expected_cost_usd": round(total_cost),
        "savings_vs_no_model_usd": round(savings_vs_baseline),
    }


def _ensure_gold_features() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM gold_bfsi_features ORDER BY app_id ASC").fetchall()
    if not rows:
        build_bfsi_loan_medallion()
        with get_conn() as conn:
            rows = conn.execute("SELECT * FROM gold_bfsi_features ORDER BY app_id ASC").fetchall()
    return [dict(r) for r in rows]


def train_and_evaluate_model(
    learning_rate: float = 0.35,
    epochs: int = 240,
    l2_reg: float = 0.01,
    decision_threshold: float = 0.45,
    include_engineered: bool = True,
    fn_loss_usd: float = 12000.0,
    fp_loss_usd: float = 1800.0,
) -> dict[str, Any]:
    """Train L2-regularized Logistic Regression on Gold BFSI features and persist run & metrics."""
    started = time.perf_counter()
    rows = _ensure_gold_features()

    active_feats = [
        f for f in FEATURE_DEFS if include_engineered or f["kind"] != "engineered"
    ]
    active_keys = [f["key"] for f in active_feats]

    train_rows = [r for r in rows if r["split"] == "train"]
    test_rows = [r for r in rows if r["split"] == "test"]

    # Standardize features using train-only stats (prevents leakage!)
    means: dict[str, float] = {}
    stds: dict[str, float] = {}
    for k in active_keys:
        vals = [float(r[k]) for r in train_rows]
        m = sum(vals) / len(vals)
        var = sum((v - m) ** 2 for v in vals) / max(1, len(vals))
        means[k] = m
        stds[k] = math.sqrt(var) or 1.0

    def encode(r: dict[str, Any]) -> list[float]:
        return [(float(r[k]) - means[k]) / stds[k] for k in active_keys]

    x_train = [encode(r) for r in train_rows]
    y_train = [int(r["default_12m"]) for r in train_rows]
    x_test = [encode(r) for r in test_rows]
    y_test = [int(r["default_12m"]) for r in test_rows]

    n = len(x_train)
    d = len(active_keys)
    weights = [0.0] * d
    bias = 0.0

    for _ in range(epochs):
        grad_w = [0.0] * d
        grad_b = 0.0
        for x, y in zip(x_train, y_train):
            z = bias + sum(w * xi for w, xi in zip(weights, x))
            err = _sigmoid(z) - y
            grad_b += err
            for j in range(d):
                grad_w[j] += err * x[j]
        bias -= learning_rate * (grad_b / n)
        for j in range(d):
            weights[j] -= learning_rate * ((grad_w[j] / n) + l2_reg * weights[j])

    test_probs = [
        _sigmoid(bias + sum(w * xi for w, xi in zip(weights, x))) for x in x_test
    ]
    roc_auc = _compute_roc_auc(y_test, test_probs)
    brier = round(
        sum((p - y) ** 2 for p, y in zip(test_probs, y_test)) / max(1, len(y_test)), 4
    )
    threshold_metrics = _evaluate_threshold(
        y_test, test_probs, decision_threshold, fn_loss_usd, fp_loss_usd
    )

    # Sweep thresholds for executive tradeoff table
    sweep = [
        _evaluate_threshold(y_test, test_probs, thr, fn_loss_usd, fp_loss_usd)
        for thr in (0.25, 0.35, 0.45, 0.55, 0.65)
    ]

    # Normalized importance
    max_abs = max((abs(w) for w in weights), default=1.0) or 1.0
    feature_importance = sorted(
        [
            {
                "key": f["key"],
                "label": f["label"],
                "kind": f["kind"],
                "weight": round(w, 4),
                "abs_importance_pct": round((abs(w) / max_abs) * 100.0, 1),
                "direction": "Increases risk" if w >= 0 else "Lowers risk",
            }
            for f, w in zip(active_feats, weights)
        ],
        key=lambda item: item["abs_importance_pct"],
        reverse=True,
    )

    duration_ms = int((time.perf_counter() - started) * 1000)
    model_id = f"mdl-{uuid.uuid4().hex[:8]}"
    created_at = _utc_now()

    model_card = {
        "model_name": "BFSI Retail & MSME Credit PD Scorer v1",
        "intended_use": "First-pass Probability of Default (PD) triage paired with human underwriting & GenAI adverse-action drafting.",
        "prohibited_uses": [
            "Fully autonomous final loan decline without human underwriter escalation inside the HITL band.",
            "Using LLMs directly to compute or override numerical PD probabilities.",
        ],
        "governance_alignment": "SR 11-7 / RBI Model Risk Principles (deterministic split, zero train-test leakage, no protected demographics).",
        "monitoring_triggers": [
            "Retrain when ROC-AUC drops below 0.78 on rolling 30-day cohort.",
            "Alert when PSI (Population Stability Index) exceeds 0.20 on DTI or Utilization.",
            "Audit adverse-action GenAI drafts weekly for verbatim feature citation compliance.",
        ],
    }

    artifact = {
        "model_id": model_id,
        "algorithm": "L2 Logistic Regression (Batch Gradient Descent)",
        "include_engineered": include_engineered,
        "hyperparams": {
            "learning_rate": learning_rate,
            "epochs": epochs,
            "l2_reg": l2_reg,
            "decision_threshold": decision_threshold,
            "fn_loss_usd": fn_loss_usd,
            "fp_loss_usd": fp_loss_usd,
        },
        "dataset": {
            "total_rows": len(rows),
            "train_rows": len(train_rows),
            "test_rows": len(test_rows),
            "default_rate_pct": round((sum(int(r["default_12m"]) for r in rows) / max(1, len(rows))) * 100.0, 1),
        },
        "metrics": {
            "roc_auc": roc_auc,
            "brier_score": brier,
            **threshold_metrics,
        },
        "threshold_sweep": sweep,
        "feature_importance": feature_importance,
        "weights": dict(zip(active_keys, [round(w, 6) for w in weights])),
        "bias": round(bias, 6),
        "means": {k: round(v, 6) for k, v in means.items()},
        "stds": {k: round(v, 6) for k, v in stds.items()},
        "model_card": model_card,
        "duration_ms": duration_ms,
        "created_at": created_at,
    }

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO bfsi_model_runs (
                model_id, algorithm, include_engineered, roc_auc, f1,
                decision_threshold, artifact_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                model_id,
                artifact["algorithm"],
                1 if include_engineered else 0,
                roc_auc,
                threshold_metrics["f1"],
                decision_threshold,
                json_dumps(artifact),
                created_at,
            ),
        )

    # Export Gold model registry summary snapshot
    (GOLD_DIR / "latest_bfsi_model_card.json").write_text(
        json.dumps(
            {
                "model_id": model_id,
                "roc_auc": roc_auc,
                "f1": threshold_metrics["f1"],
                "savings_vs_no_model_usd": threshold_metrics["savings_vs_no_model_usd"],
                "model_card": model_card,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return artifact


def get_latest_model_artifact() -> dict[str, Any]:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT artifact_json FROM bfsi_model_runs ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
    if row:
        return json.loads(row["artifact_json"])
    return train_and_evaluate_model()


def score_and_explain_applicant(
    credit_score: int,
    debt_to_income: float,
    utilization_ratio: float,
    missed_payments_12m: int,
    annual_income_usd: float,
    loan_amount_usd: float,
    tenure_months: int,
    segment: str = "Retail Salaried",
) -> dict[str, Any]:
    """Score a single BFSI loan application using the latest Gold model and produce a grounded GenAI memo."""
    model = get_latest_model_artifact()
    lti = min(3.0, loan_amount_usd / max(1.0, annual_income_usd))
    raw_features = {
        "debt_to_income": debt_to_income,
        "credit_score_risk": 1.0 - (credit_score / 850.0),
        "utilization_ratio": utilization_ratio,
        "missed_payments_norm": min(1.0, missed_payments_12m / 5.0),
        "loan_to_income": lti / 3.0,
        "thin_tenure_risk": 1.0 - min(tenure_months, 120) / 120.0,
    }
    label_map = {f["key"]: f["label"] for f in FEATURE_DEFS}

    z = float(model["bias"])
    contributions: list[dict[str, Any]] = []
    for k, w in model["weights"].items():
        std_val = (raw_features[k] - model["means"][k]) / (model["stds"][k] or 1.0)
        contrib = w * std_val
        z += contrib
        contributions.append(
            {
                "key": k,
                "label": label_map.get(k, k),
                "feature_value": round(raw_features[k], 3),
                "log_odds_contribution": round(contrib, 3),
                "effect": "Risk Driver" if contrib >= 0 else "Protective Factor",
            }
        )

    pd_prob = round(_sigmoid(z), 4)
    pd_pct = round(pd_prob * 100.0, 1)
    threshold = float(model["hyperparams"]["decision_threshold"])
    low_band = max(0.05, round(threshold - 0.13, 2))
    high_band = min(0.95, round(threshold + 0.17, 2))

    if pd_prob < low_band:
        risk_tier = "Low"
        action = "Auto-Approve (Standard Monitoring)"
    elif pd_prob <= high_band:
        risk_tier = "Medium (HITL Band)"
        action = "Route to Human Underwriter Review"
    else:
        risk_tier = "High"
        action = "Decline Recommendation + Adverse-Action Review"

    contributions.sort(key=lambda c: abs(c["log_odds_contribution"]), reverse=True)
    top_risk = [c for c in contributions if c["log_odds_contribution"] > 0][:3]
    top_protective = [c for c in contributions if c["log_odds_contribution"] < 0][:2]

    driver_text = (
        "; ".join(f"{c['label']} ({c['feature_value']}, +{c['log_odds_contribution']})" for c in top_risk)
        or "no major elevated risk drivers"
    )
    prompt = (
        f"Draft a concise, regulator-safe 3-sentence BFSI underwriting / adverse-action memo. "
        f"Segment: {segment}. Exact ML PD Score: {pd_pct}% (threshold {round(threshold*100,1)}%). "
        f"Risk Tier: {risk_tier}. Action: {action}. "
        f"Top drivers (quote verbatim): {driver_text}. "
        f"Do not invent any numbers or reference protected demographics."
    )
    llm_memo, provider_used = complete_text(
        system_prompt="You are a BFSI Credit Risk Explainability Agent operating under SR 11-7 and RBI model governance. Quote exact ML scores only.",
        user_prompt=prompt,
        max_tokens=180,
    )

    memo = llm_memo.strip() if llm_memo else (
        f"Model `{model['model_id']}` estimates a **{pd_pct}%** 12-month Probability of Default "
        f"for this {segment} application (decision threshold: **{round(threshold * 100, 1)}%**, "
        f"tier: **{risk_tier}**). Primary upward risk drivers: {driver_text}. "
        f"Recommended workflow disposition: **{action}** — no protected demographic attributes "
        f"were used, and all numeric figures originate directly from the Gold feature store."
    )

    return {
        "model_id": model["model_id"],
        "pd_probability": pd_prob,
        "pd_percent": pd_pct,
        "decision_threshold": threshold,
        "hitl_band": [low_band, high_band],
        "risk_tier": risk_tier,
        "recommended_action": action,
        "contributions": contributions,
        "top_risk_drivers": top_risk,
        "top_protective_factors": top_protective,
        "explanation_memo": memo,
        "provider_used": provider_used,
    }
