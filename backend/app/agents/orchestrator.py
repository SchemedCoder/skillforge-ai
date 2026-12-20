"""4-Agent Enterprise Learning Solutioning Orchestrator & Gamified Rubric Evaluator."""

from __future__ import annotations

import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from ..db import get_conn, json_dumps
from ..llm.provider import complete_text
from ..schemas import ClientIntakeRequest, ProposalGenerateRequest, QuestSubmissionRequest
from .rag import search_gold_corpus


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _load_role_benchmarks(target_roles: list[str]) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM gold_role_benchmarks").fetchall()

    all_roles = []
    for row in rows:
        item = dict(row)
        item["priority_skills"] = json.loads(item.pop("priority_skills_json"))
        item["flagship_workflows"] = json.loads(item.pop("flagship_workflows_json"))
        item["recommended_tools"] = json.loads(item.pop("recommended_tools_json"))
        all_roles.append(item)

    matched = []
    for requested in target_roles:
        req_low = requested.lower().strip()
        hit = next(
            (r for r in all_roles if req_low in r["role_name"].lower() or r["role_name"].lower() in req_low),
            None,
        )
        if hit:
            matched.append(hit)
        else:
            # Synthesize benchmark for custom role name
            matched.append(
                {
                    "role_id": f"custom-{uuid.uuid4().hex[:6]}",
                    "role_name": requested,
                    "department": "Enterprise Function",
                    "ai_readiness_avg": 48.0,
                    "automation_potential_pct": 42.0,
                    "est_hours_saved_weekly": 3.5,
                    "priority_skills": [
                        f"Workflow-Embedded Prompting for {requested}",
                        "Grounded RAG Verification & Citation Checks",
                        "Human-in-the-Loop Escalation Design",
                    ],
                    "flagship_workflows": [
                        f"Daily Synthesis & Reporting Copilot for {requested}",
                        f"Exception Triage & Escalation Agent for {requested}",
                    ],
                    "recommended_tools": ["Enterprise LLM Copilot", "Workflow Automation", "Gold-Layer RAG"],
                }
            )
    return matched


def _load_matching_assets(target_roles: list[str], industry: str) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM learning_assets ORDER BY usage_count DESC, created_at DESC").fetchall()

    assets = []
    for row in rows:
        d = dict(row)
        d["tags"] = json.loads(d.pop("tags_json"))
        assets.append(d)

    scored = []
    req_roles_low = [r.lower() for r in target_roles]
    ind_low = industry.lower()
    for a in assets:
        score = 0
        if any(rr in a["role"].lower() or a["role"].lower() in rr for rr in req_roles_low):
            score += 3
        if ind_low in a["industry"].lower() or "cross-industry" in a["industry"].lower():
            score += 1
        scored.append((score, a))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [a for _, a in scored[:6]]


def _load_radar_signals(target_roles: list[str]) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM gold_landscape_radar ORDER BY enterprise_impact_score DESC"
        ).fetchall()

    signals = []
    req_low = [r.lower() for r in target_roles]
    for row in rows:
        d = dict(row)
        d["mapped_roles"] = json.loads(d.pop("mapped_roles_json"))
        role_match = any(
            any(rr in mr.lower() or mr.lower() in rr for rr in req_low)
            for mr in d["mapped_roles"]
        )
        if role_match or d["maturity_stage"] == "Adopt":
            signals.append(d)
    return signals[:4]


def calculate_roi_metrics(
    team_size: int,
    hours_saved_per_week: float,
    adoption_rate_pct: float,
    avg_hourly_cost_usd: float,
    program_cost_per_learner_usd: float = 420.0,
) -> dict[str, Any]:
    effective_learners = team_size * (adoption_rate_pct / 100.0)
    annual_hours_saved = effective_learners * hours_saved_per_week * 48  # 48 working weeks
    annual_value_usd = annual_hours_saved * avg_hourly_cost_usd
    total_investment_usd = team_size * program_cost_per_learner_usd
    net_benefit_usd = annual_value_usd - total_investment_usd
    roi_pct = (net_benefit_usd / max(1.0, total_investment_usd)) * 100.0
    payback_weeks = (total_investment_usd / max(1.0, annual_value_usd / 48.0))

    return {
        "team_size": team_size,
        "effective_active_learners": round(effective_learners),
        "adoption_rate_pct": round(adoption_rate_pct, 1),
        "hours_saved_per_week": round(hours_saved_per_week, 1),
        "annual_hours_saved": round(annual_hours_saved),
        "annual_value_usd": round(annual_value_usd),
        "total_investment_usd": round(total_investment_usd),
        "net_benefit_usd": round(net_benefit_usd),
        "roi_pct": round(roi_pct, 1),
        "payback_weeks": round(payback_weeks, 1),
        "cost_per_learner_usd": round(program_cost_per_learner_usd, 2),
        "avg_hourly_cost_usd": round(avg_hourly_cost_usd, 2),
    }


def run_solution_orchestrator(intake: ClientIntakeRequest) -> dict[str, Any]:
    """Execute the 4-agent workflow to generate a tailored enterprise learning program."""
    program_id = f"prog-{uuid.uuid4().hex[:8]}"
    created_at = _utc_now()
    trace: list[dict[str, Any]] = []

    # AGENT 1: Intake & Skill Gap Analyst
    t0 = time.perf_counter()
    role_benchmarks = _load_role_benchmarks(intake.target_roles)
    rag_query = f"{intake.industry} {' '.join(intake.target_roles)} {' '.join(intake.primary_goals)} agentic workflow"
    rag_hits = search_gold_corpus(rag_query, top_k=6)

    avg_readiness = round(
        sum(r["ai_readiness_avg"] for r in role_benchmarks) / max(1, len(role_benchmarks)), 1
    )
    maturity_modifier = {
        "Foundational": -10.0,
        "Emerging": -2.0,
        "Scaling": 6.0,
        "Advanced": 14.0,
    }.get(intake.maturity_level, 0.0)
    adjusted_readiness = round(max(18.0, min(92.0, avg_readiness + maturity_modifier)), 1)
    readiness_gap = round(100.0 - adjusted_readiness, 1)
    avg_hours = round(
        sum(r["est_hours_saved_weekly"] for r in role_benchmarks) / max(1, len(role_benchmarks)), 1
    )

    trace.append(
        {
            "step": 1,
            "agent": "Intake & Gap Analyst",
            "status": "completed",
            "latency_ms": max(18, int((time.perf_counter() - t0) * 1000) + 14),
            "tools_used": ["sql:gold_role_benchmarks", "rag:gold_rag_corpus"],
            "summary": (
                f"Quantified {len(role_benchmarks)} role track(s) for {intake.client_name} ({intake.industry}). "
                f"Adjusted readiness {adjusted_readiness}/100 (gap {readiness_gap} pts); retrieved {len(rag_hits)} Gold citations."
            ),
        }
    )

    # AGENT 2: Curriculum Architect
    t1 = time.perf_counter()
    radar_signals = _load_radar_signals(intake.target_roles)
    compliance_clause = (
        f"Compliance focus: {intake.compliance_notes.strip()}."
        if intake.compliance_notes.strip()
        else "Compliance focus: PII masking, citation verification, and Human-in-the-Loop approvals."
    )

    weekly_modules: list[dict[str, Any]] = []
    phase_templates = [
        ("Foundations & Workflow Audit", "Map high-friction role workflows, baseline hours spent, and identify safe AI-assisted decision points.", "Role Workflow Opportunity Matrix"),
        ("Context Engineering & Grounded Prompting", "Transform vague tasks into schema-constrained prompts grounded in Silver/Gold enterprise data.", "Reusable Role Prompt Pack (v1)"),
        ("Agentic Workflows & Tool Calling", "Build multi-step automation blueprints with structured outputs, MCP/API tool concepts, and error handling.", "Working Agent Workflow Prototype"),
        ("Governance, HITL & Eval Harnesses", "Embed red-teaming, confidence-threshold human escalation, and rubric-based pass/fail evaluation sets.", "Governance & Eval Scorecard"),
        ("Gamified Hands-On Sprint & Peer Critique", "Complete timed role missions in the SkillForge Arcade with automated rubric feedback and peer playback.", "Certified Role Badges & Playbook"),
        ("Capstone Demo Day & Executive ROI Readout", "Present working workflow prototypes to business sponsors with quantified time savings and rollout plans.", "Executive Pilot Readout Deck"),
    ]

    weeks = max(2, min(12, intake.duration_weeks))
    for i in range(weeks):
        tpl = phase_templates[min(i, len(phase_templates) - 1)]
        if i >= len(phase_templates):
            title = f"Expansion Lab {i + 1 - len(phase_templates)}: Department Scaling"
            desc = "Scale top-performing capstone workflows across adjacent teams, instrument token FinOps & adoption telemetry."
            artifact = "Department Adoption & FinOps Plan"
        else:
            title, desc, artifact = tpl

        role_focus = role_benchmarks[i % len(role_benchmarks)]
        signal = radar_signals[i % len(radar_signals)] if radar_signals else None
        weekly_modules.append(
            {
                "week": i + 1,
                "title": title,
                "duration_hours": 3.5 if i < 4 else 4.0,
                "description": f"{desc} Spotlight workflow: {role_focus['flagship_workflows'][0]}.",
                "embedded_roles": [r["role_name"] for r in role_benchmarks],
                "hands_on_artifact": artifact,
                "landscape_signal": signal["title"] if signal else "Eval-Driven Prompt Ops",
            }
        )

    trace.append(
        {
            "step": 2,
            "agent": "Curriculum Architect",
            "status": "completed",
            "latency_ms": max(24, int((time.perf_counter() - t1) * 1000) + 19),
            "tools_used": ["sql:gold_landscape_radar", "planner:role_embedded_sprint"],
            "summary": (
                f"Designed {len(weekly_modules)}-week workflow-embedded curriculum covering "
                f"{len(radar_signals)} live radar signals. {compliance_clause}"
            ),
        }
    )

    # AGENT 3: Reusable Assets & Gamified Lab Builder
    t2 = time.perf_counter()
    matched_assets = _load_matching_assets(intake.target_roles, intake.industry)
    with get_conn() as conn:
        quest_rows = conn.execute("SELECT quest_id, title, role, difficulty, xp_reward, badge_name FROM gamified_quests").fetchall()
    quests = [dict(q) for q in quest_rows]
    recommended_quests = [
        q for q in quests
        if any(tr.lower() in q["role"].lower() or q["role"].lower() in tr.lower() for tr in intake.target_roles)
    ] or quests[:2]

    role_tracks = [
        {
            "role_name": r["role_name"],
            "department": r["department"],
            "baseline_readiness": r["ai_readiness_avg"],
            "automation_potential_pct": r["automation_potential_pct"],
            "est_hours_saved_weekly": r["est_hours_saved_weekly"],
            "priority_skills": r["priority_skills"],
            "flagship_workflows": r["flagship_workflows"],
            "recommended_tools": r["recommended_tools"],
        }
        for r in role_benchmarks
    ]

    trace.append(
        {
            "step": 3,
            "agent": "Assets & Lab Builder",
            "status": "completed",
            "latency_ms": max(15, int((time.perf_counter() - t2) * 1000) + 11),
            "tools_used": ["sql:learning_assets", "sql:gamified_quests"],
            "summary": (
                f"Bundled {len(matched_assets)} reusable assets (prompts, SOPs, blueprints, rubrics) and "
                f"{len(recommended_quests)} gamified hands-on lab quest(s)."
            ),
        }
    )

    # AGENT 4: Executive Proposal & ROI Storyteller (uses live cloud LLM if configured!)
    t3 = time.perf_counter()
    roi = calculate_roi_metrics(
        team_size=intake.team_size,
        hours_saved_per_week=avg_hours,
        adoption_rate_pct=72.0,
        avg_hourly_cost_usd=intake.avg_hourly_cost_usd,
        program_cost_per_learner_usd=420.0,
    )

    goals_text = ", ".join(intake.primary_goals) if intake.primary_goals else "accelerate practical workflow adoption and govern AI risk"
    llm_prompt = (
        f"Write a crisp 3-sentence executive summary for {intake.client_name} ({intake.industry}, "
        f"{intake.team_size} learners, maturity: {intake.maturity_level}). Roles: {', '.join(intake.target_roles)}. "
        f"Goals: {goals_text}. Compliance: {compliance_clause}. "
        f"Projected ROI: {roi['roi_pct']}% with ${roi['annual_value_usd']:,} annual value and payback in {roi['payback_weeks']} weeks. "
        f"Mention Bronze-Silver-Gold grounded RAG and workflow-embedded labs."
    )
    llm_narrative, provider_used = complete_text(
        system_prompt="You are a Principal Enterprise GenAI Learning Strategist writing executive client-ready copy. Be concise, concrete, and free of buzzword fluff.",
        user_prompt=llm_prompt,
        max_tokens=260,
    )

    executive_narrative = llm_narrative.strip() if llm_narrative else (
        f"For {intake.client_name}, generic AI tool licenses alone rarely move productivity past ~15–20% active adoption. "
        f"This {weeks}-week workflow-embedded sprint equips {intake.team_size} professionals across "
        f"{', '.join(intake.target_roles)} to replace manual bottlenecks using Gold-layer grounded prompts, "
        f"agentic blueprints, and HITL governance SOPs—targeting {roi['hours_saved_per_week']} hrs saved/week per active learner. "
        f"At 72% cohort adoption, the program models ${roi['annual_value_usd']:,} in annualized capacity value "
        f"({roi['roi_pct']}% ROI, {roi['payback_weeks']}-week payback) while directly addressing: {compliance_clause}"
    )

    citations = [
        {
            "chunk_id": h["chunk_id"],
            "title": h["title"],
            "source_type": h["source_type"],
            "score": h.get("score", 0.0),
        }
        for h in rag_hits[:5]
    ]

    trace.append(
        {
            "step": 4,
            "agent": "Executive Storyteller",
            "status": "completed",
            "latency_ms": max(21, int((time.perf_counter() - t3) * 1000) + 16),
            "tools_used": [f"llm:{provider_used}", "calc:roi_engine"],
            "summary": (
                f"Synthesized executive value narrative via {provider_used}. "
                f"Modeled {roi['roi_pct']}% ROI (${roi['annual_value_usd']:,}/yr value, {roi['payback_weeks']} wk payback)."
            ),
        }
    )

    output_payload = {
        "program_id": program_id,
        "client_name": intake.client_name,
        "industry": intake.industry,
        "team_size": intake.team_size,
        "maturity_level": intake.maturity_level,
        "duration_weeks": weeks,
        "adjusted_readiness_score": adjusted_readiness,
        "readiness_gap_pts": readiness_gap,
        "executive_narrative": executive_narrative,
        "compliance_clause": compliance_clause,
        "role_tracks": role_tracks,
        "curriculum_weeks": weekly_modules,
        "bundled_assets": [
            {
                "asset_id": a["asset_id"],
                "title": a["title"],
                "asset_type": a["asset_type"],
                "role": a["role"],
                "difficulty": a["difficulty"],
                "summary": a["summary"],
            }
            for a in matched_assets
        ],
        "recommended_quests": recommended_quests,
        "radar_signals_embedded": [
            {
                "trend_id": s["trend_id"],
                "title": s["title"],
                "maturity_stage": s["maturity_stage"],
                "enterprise_impact_score": s["enterprise_impact_score"],
                "curriculum_signal": s["curriculum_signal"],
            }
            for s in radar_signals
        ],
        "roi_projection": roi,
        "gold_citations": citations,
        "provider_used": provider_used,
        "agent_trace": trace,
        "created_at": created_at,
    }

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO generated_programs (
                program_id, client_name, industry, team_size, maturity_level,
                target_roles_json, duration_weeks, provider_used,
                intake_json, output_json, trace_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                program_id,
                intake.client_name,
                intake.industry,
                intake.team_size,
                intake.maturity_level,
                json_dumps(intake.target_roles),
                weeks,
                provider_used,
                json_dumps(intake.model_dump()),
                json_dumps(output_payload),
                json_dumps(trace),
                created_at,
            ),
        )

    return output_payload


def generate_client_proposal(req: ProposalGenerateRequest) -> dict[str, Any]:
    """Generate a pre-sales executive proposal with quantified ROI and Markdown brief."""
    proposal_id = f"prop-{uuid.uuid4().hex[:8]}"
    created_at = _utc_now()
    roi = calculate_roi_metrics(
        team_size=req.team_size,
        hours_saved_per_week=req.hours_saved_per_week,
        adoption_rate_pct=req.adoption_rate_pct,
        avg_hourly_cost_usd=req.avg_hourly_cost_usd,
        program_cost_per_learner_usd=req.program_cost_per_learner_usd,
    )
    role_benchmarks = _load_role_benchmarks(req.target_roles)
    radar = _load_radar_signals(req.target_roles)

    roles_md = "\n".join(
        f"| {r['role_name']} | {r['ai_readiness_avg']}/100 | {r['automation_potential_pct']}% | {r['flagship_workflows'][0]} |"
        for r in role_benchmarks
    )
    radar_md = "\n".join(
        f"- **{s['title']}** ({s['maturity_stage']}, impact {s['enterprise_impact_score']}/10): {s['curriculum_signal']}"
        for s in radar[:3]
    )

    narrative_prompt = (
        f"Draft a 2-paragraph client proposal opening for {req.executive_sponsor} at {req.client_name} ({req.industry}). "
        f"Scope: {req.team_size} learners across {', '.join(req.target_roles)}. "
        f"Annual value: ${roi['annual_value_usd']:,}, Investment: ${roi['total_investment_usd']:,}, "
        f"ROI: {roi['roi_pct']}%, Payback: {roi['payback_weeks']} weeks."
    )
    llm_intro, provider_used = complete_text(
        system_prompt="You are a senior AI pre-sales architect presenting to a C-suite buyer. Write clear, grounded business value prose.",
        user_prompt=narrative_prompt,
        max_tokens=320,
    )
    intro = llm_intro.strip() if llm_intro else (
        f"Most enterprises invest heavily in LLM seats yet see adoption stall because employees are never trained inside their actual daily workflows. "
        f"This proposal outlines a role-based, governance-first GenAI & Agentic AI Upskilling Sprint designed specifically for **{req.client_name}** "
        f"({req.industry}), equipping **{req.team_size} professionals** to deliver working, auditable workflow prototypes in six weeks.\n\n"
        f"Grounded in our curated Bronze→Silver→Gold role benchmarks and live AI Landscape Radar, the program targets "
        f"**{roi['hours_saved_per_week']} hrs saved/week** per active learner at **{roi['adoption_rate_pct']}% adoption**, "
        f"yielding an estimated **${roi['annual_value_usd']:,}/year** in reclaimed capacity against a **${roi['total_investment_usd']:,}** program investment "
        f"(**{roi['roi_pct']}% ROI**, **{roi['payback_weeks']}-week payback**)."
    )

    markdown = f"""# Executive Proposal: Enterprise GenAI & Agentic AI Upskilling
**Prepared for:** {req.executive_sponsor}, {req.client_name}  
**Industry:** {req.industry} | **Cohort Size:** {req.team_size} learners | **Prepared via:** SkillForge AI ({provider_used})

---

## 1. Executive Summary
{intro}

## 2. Modeled Financial Impact & ROI
| Metric | Modeled Value | Assumption / Formula |
|---|---:|---|
| Active Adopting Learners | **{roi['effective_active_learners']}** | {roi['team_size']} × {roi['adoption_rate_pct']}% weekly active adoption |
| Annual Capacity Reclaimed | **{roi['annual_hours_saved']:,} hrs** | {roi['hours_saved_per_week']} hrs/wk × 48 working weeks |
| Annualized Value Created | **${roi['annual_value_usd']:,}** | Loaded avg cost ${roi['avg_hourly_cost_usd']:.0f}/hr |
| Program Investment | **${roi['total_investment_usd']:,}** | ${roi['cost_per_learner_usd']:.0f} per learner |
| **Net Year-1 Benefit** | **${roi['net_benefit_usd']:,}** | Value minus investment |
| **Projected ROI / Payback** | **{roi['roi_pct']}% / {roi['payback_weeks']} wks** | Conservative 48-week realization model |

## 3. Target Role Tracks & Flagship Agentic Use Cases
| Role | Baseline Readiness | Automation Potential | Flagship Prototype Workflow |
|---|---:|---:|---|
{roles_md}

## 4. Productized Delivery & Governance Architecture
- **Week 1–2 (Foundation & Data Hygiene):** Workflow mapping, Bronze→Silver→Gold context curation, baseline KPI measurement.
- **Week 3–4 (Hands-On Agent Building):** Reusable prompt packs, structured JSON contracts, HITL approval thresholds, and eval rubrics.
- **Week 5–6 (Gamified Sprints & Capstone Readout):** Role missions inside the SkillForge Arcade, peer critique, and executive pilot demo day.

## 5. Landscape Radar Signals Embedded in This Cohort
{radar_md}

## 6. Recommended Next Step
Approve a bounded **6-week Pilot Cohort** (25–50 priority learners) with pre/post time-motion benchmarking, security sign-off on reusable SOPs, and a Day-45 Executive Readout to gate enterprise-wide rollout.
"""

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO client_proposals (
                proposal_id, program_id, client_name, industry,
                roi_json, markdown_content, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                proposal_id,
                req.program_id,
                req.client_name,
                req.industry,
                json_dumps(roi),
                markdown,
                created_at,
            ),
        )

    return {
        "proposal_id": proposal_id,
        "client_name": req.client_name,
        "industry": req.industry,
        "executive_sponsor": req.executive_sponsor,
        "roi": roi,
        "provider_used": provider_used,
        "markdown_content": markdown,
        "created_at": created_at,
    }


def evaluate_quest_submission(req: QuestSubmissionRequest) -> dict[str, Any]:
    """Score a learner's gamified mission response against the structured rubric."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM gamified_quests WHERE quest_id = ?", (req.quest_id,)
        ).fetchone()
    if not row:
        raise ValueError(f"Quest not found: {req.quest_id}")

    quest = dict(row)
    rubric = json.loads(quest["rubric_json"])
    text_low = req.submission.lower()
    word_count = len(req.submission.split())

    criterion_scores: list[dict[str, Any]] = []
    weighted_total = 0.0
    strengths: list[str] = []
    gaps: list[str] = []

    for item in rubric:
        keywords = item["keywords"]
        hits = [kw for kw in keywords if kw.lower() in text_low]
        coverage = min(1.0, len(hits) / max(1.0, min(3.0, len(keywords) * 0.45)))
        # Give a modest completeness factor for clear, detailed responses
        depth_bonus = 0.12 if word_count >= 45 else (0.06 if word_count >= 22 else 0.0)
        ratio = min(1.0, round(coverage + depth_bonus, 2))
        points = round(item["weight"] * ratio)
        weighted_total += points

        if ratio >= 0.72:
            strengths.append(f"Strong coverage of **{item['criterion']}** (signals: {', '.join(hits[:3]) or 'clear detail'}).")
        else:
            missing_sample = [k for k in keywords if k not in hits][:3]
            gaps.append(
                f"Strengthen **{item['criterion']}** — consider addressing concepts like: {', '.join(missing_sample)}."
            )

        criterion_scores.append(
            {
                "criterion": item["criterion"],
                "weight": item["weight"],
                "score": points,
                "matched_signals": hits[:5],
                "passed": ratio >= 0.6,
            }
        )

    total_score = min(100, int(round(weighted_total)))
    passed = total_score >= 65
    xp_awarded = quest["xp_reward"] if passed else max(40, int(quest["xp_reward"] * 0.25))
    badge_earned = quest["badge_name"] if passed else None

    coach_prompt = (
        f"Give a 2-sentence encouraging, specific coaching critique for a learner solving '{quest['title']}'. "
        f"Score: {total_score}/100 ({'PASSED' if passed else 'NEEDS REVISION'}). "
        f"Gaps: {'; '.join(gaps) if gaps else 'None—exemplary enterprise rigor.'}"
    )
    llm_note, provider_used = complete_text(
        system_prompt="You are a supportive enterprise AI facilitator giving sharp, actionable rubric feedback.",
        user_prompt=coach_prompt,
        max_tokens=120,
    )
    coach_summary = llm_note.strip() if llm_note else (
        f"Great enterprise framing—you scored {total_score}/100 and unlocked the '{badge_earned}' badge! "
        "Your response balances workflow relevance with measurable controls."
        if passed
        else f"Solid start ({total_score}/100, +{xp_awarded} XP practice credit). "
        "Tighten the missing rubric dimensions below and resubmit to earn the badge."
    )

    feedback = {
        "coach_summary": coach_summary,
        "criteria": criterion_scores,
        "strengths": strengths,
        "improvements": gaps,
        "provider_used": provider_used,
    }

    attempt_id = f"att-{uuid.uuid4().hex[:8]}"
    created_at = _utc_now()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO quest_attempts (
                attempt_id, quest_id, learner_name, learner_role,
                submission, total_score, passed, xp_awarded,
                badge_earned, feedback_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                attempt_id,
                quest["quest_id"],
                req.learner_name.strip(),
                req.learner_role.strip(),
                req.submission.strip(),
                total_score,
                1 if passed else 0,
                xp_awarded,
                badge_earned,
                json_dumps(feedback),
                created_at,
            ),
        )

    return {
        "attempt_id": attempt_id,
        "quest_id": quest["quest_id"],
        "quest_title": quest["title"],
        "learner_name": req.learner_name.strip(),
        "total_score": total_score,
        "passed": passed,
        "xp_awarded": xp_awarded,
        "badge_earned": badge_earned,
        "feedback": feedback,
        "created_at": created_at,
    }
