"""Curated enterprise GenAI & Agentic AI raw seed data (Bronze layer inputs)."""

from __future__ import annotations

from typing import Any


RAW_ROLE_TAXONOMIES: list[dict[str, Any]] = [
    {
        "role_id": "role-pm",
        "role_name": "Product Manager",
        "department": "Product & Strategy",
        "ai_readiness_avg": 58.0,
        "automation_potential_pct": 44.0,
        "est_hours_saved_weekly": 4.2,
        "priority_skills": [
            "PRD & Discovery Synthesis with LLMs",
            "Agentic Workflow Scoping",
            "AI Eval Criteria & Guardrails",
            "Rapid Prototype Validation",
        ],
        "flagship_workflows": [
            "Voice-of-Customer Ticket Clustering to Prioritized Spec",
            "Competitive Intelligence Digest Agent with Citation Checks",
            "PRD Red-Team Review Bot (Edge Cases, Risk & Metrics)",
        ],
        "recommended_tools": ["Claude / GPT-4o", "Azure AI Foundry", "LangGraph", "Notion AI"],
    },
    {
        "role_id": "role-swe",
        "role_name": "Software Engineer",
        "department": "Engineering & Data",
        "ai_readiness_avg": 71.0,
        "automation_potential_pct": 52.0,
        "est_hours_saved_weekly": 6.5,
        "priority_skills": [
            "Tool-Calling & MCP Integrations",
            "RAG Retrieval & Hybrid Indexing",
            "Deterministic Eval Harnesses",
            "Production Observability & FinOps",
        ],
        "flagship_workflows": [
            "Automated PR Review & Security Check Agent",
            "Incident Triage Agent with Log Retrieval & Runbook Synthesis",
            "Bronze-Silver-Gold Data Quality & Schema Drift Copilot",
        ],
        "recommended_tools": ["LangGraph", "MCP Servers", "AWS Bedrock / Azure OpenAI", "Pytest Evals"],
    },
    {
        "role_id": "role-fin",
        "role_name": "Finance Analyst",
        "department": "Finance & FP&A",
        "ai_readiness_avg": 46.0,
        "automation_potential_pct": 49.0,
        "est_hours_saved_weekly": 5.1,
        "priority_skills": [
            "Variance Narrative Automation",
            "Structured Extraction from Contracts & Invoices",
            "Citation-Bound Reconciliation Prompts",
            "Audit Trail & Hallucination Controls",
        ],
        "flagship_workflows": [
            "Month-End Close Variance Commentary Agent",
            "Policy-Compliant Expense & PO Exception Reviewer",
            "Board Pack KPI Summary with Formula Verification",
        ],
        "recommended_tools": ["Excel Copilot", "Azure Document Intelligence", "Structured JSON LLM", "Power BI"],
    },
    {
        "role_id": "role-hr",
        "role_name": "HR Business Partner",
        "department": "People & Learning",
        "ai_readiness_avg": 49.0,
        "automation_potential_pct": 41.0,
        "est_hours_saved_weekly": 3.8,
        "priority_skills": [
            "Bias-Aware Prompt Engineering",
            "Role-Based Skills Gap Mapping",
            "Policy RAG Assistant Governance",
            "Change Management & AI Adoption Nudges",
        ],
        "flagship_workflows": [
            "Internal Mobility & Upskilling Path Recommender",
            "Structured Interview Rubric & Feedback Synthesizer",
            "HR Policy Q&A Assistant with Escalation Routing",
        ],
        "recommended_tools": ["Microsoft 365 Copilot", "ServiceNow AI", "Skills Taxonomy Agent"],
    },
    {
        "role_id": "role-sales",
        "role_name": "Sales & Pre-Sales Lead",
        "department": "Revenue & GTM",
        "ai_readiness_avg": 54.0,
        "automation_potential_pct": 47.0,
        "est_hours_saved_weekly": 4.9,
        "priority_skills": [
            "Account Research & Trigger Synthesis",
            "RFP & Proposal First-Draft Automation",
            "Value-Based ROI Storytelling",
            "Discovery Call Coaching Loops",
        ],
        "flagship_workflows": [
            "Multi-Source Account Brief & Pain-Point Mapper",
            "RFP Compliance Matrix & Draft Answer Agent",
            "Executive Demo Narrative & Objection-Handling Simulator",
        ],
        "recommended_tools": ["CRM Copilot", "Perplexity / Search RAG", "Proposal Agent", "Gong AI"],
    },
    {
        "role_id": "role-ops",
        "role_name": "Operations Manager",
        "department": "Operations & Supply Chain",
        "ai_readiness_avg": 43.0,
        "automation_potential_pct": 46.0,
        "est_hours_saved_weekly": 4.5,
        "priority_skills": [
            "SOP-to-Agent Workflow Decomposition",
            "Human-in-the-Loop Escalation Design",
            "SLA Anomaly Summarization",
            "Vendor Communication Automation",
        ],
        "flagship_workflows": [
            "Ticket Routing & Root-Cause Digest Orchestrator",
            "Supplier SLA Risk Alert & Mitigation Drafter",
            "Shift Handover Brief Generator from Telemetry Logs",
        ],
        "recommended_tools": ["n8n / Power Automate", "AWS Step Functions", "Agent Orchestrator"],
    },
    {
        "role_id": "role-credit",
        "role_name": "Credit Risk Analyst",
        "department": "BFSI Risk & Underwriting",
        "ai_readiness_avg": 51.0,
        "automation_potential_pct": 54.0,
        "est_hours_saved_weekly": 5.8,
        "priority_skills": [
            "Feature-Backed Credit Memo Drafting",
            "Model Interpretability & Adverse-Action Narratives",
            "Covenant Breach Triage Prompts",
            "SR 11-7 / RBI Model Risk Governance",
        ],
        "flagship_workflows": [
            "Hybrid PD Model + Credit Committee Memo Synthesizer",
            "Automated Financial Statement Ratio & Covenant Checker",
            "Adverse-Action Notice Generator with Feature Citations",
        ],
        "recommended_tools": ["Python ML / Gold Feature Store", "Azure OpenAI / Bedrock", "SHAP-Style Explanations", "HITL Underwriting Queue"],
    },
    {
        "role_id": "role-aml",
        "role_name": "AML & Fraud Investigator",
        "department": "BFSI Financial Crime",
        "ai_readiness_avg": 48.0,
        "automation_potential_pct": 57.0,
        "est_hours_saved_weekly": 6.2,
        "priority_skills": [
            "SAR Narrative Automation with Evidence Links",
            "False-Positive Alert Triage Modeling",
            "Sanctions & Adverse-Media Summarization",
            "Audit-Immutable Decision Logging",
        ],
        "flagship_workflows": [
            "Alert Disposition & SAR Draft Agent (Human Sign-Off)",
            "Cross-Channel Mule Pattern Risk Summarizer",
            "Regulatory Evidence Pack Builder for Compliance Audits",
        ],
        "recommended_tools": ["Graph/ML Risk Scorer", "LangGraph", "Gold Case Corpus RAG", "Case Management API"],
    },
    {
        "role_id": "role-rm",
        "role_name": "Relationship Manager",
        "department": "BFSI Corporate & Wealth",
        "ai_readiness_avg": 52.0,
        "automation_potential_pct": 46.0,
        "est_hours_saved_weekly": 4.7,
        "priority_skills": [
            "Client Portfolio Briefing Synthesis",
            "Suitability-Checked Product Recommendations",
            "Regulatory Disclosure Verification",
            "Meeting Follow-Up CRM Automation",
        ],
        "flagship_workflows": [
            "Pre-Call 360 Account & News Trigger Briefing Agent",
            "Compliance-Safe Wealth Review Summary Drafter",
            "Renewal Risk & Cross-Sell Opportunity Assistant",
        ],
        "recommended_tools": ["CRM Copilot", "Policy RAG", "Structured Proposal Templates"],
    },
    # Intentional duplicate raw row to showcase Silver-layer deduplication
    {
        "role_id": "role-pm",
        "role_name": "product manager",
        "department": "Product & Strategy",
        "ai_readiness_avg": 58.0,
        "automation_potential_pct": 44.0,
        "est_hours_saved_weekly": 4.2,
        "priority_skills": ["PRD & Discovery Synthesis with LLMs"],
        "flagship_workflows": [],
        "recommended_tools": [],
    },
]

RAW_LANDSCAPE_RADAR: list[dict[str, Any]] = [
    {
        "trend_id": "trend-mcp",
        "title": "Model Context Protocol (MCP) Standardization",
        "category": "Agent Interoperability",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 9.4,
        "recommended_action": "Add a hands-on MCP tool-wiring lab to Engineering and Solution Architect tracks.",
        "mapped_roles": ["Software Engineer", "Product Manager"],
        "curriculum_signal": "Replace brittle custom REST glue demos with reusable MCP server blueprints.",
        "source_date": "2026-11-18",
    },
    {
        "trend_id": "trend-evals",
        "title": "Eval-Driven Prompt & Agent Operations",
        "category": "Quality & Governance",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 9.2,
        "recommended_action": "Require golden dataset rubrics before learners graduate any role track.",
        "mapped_roles": ["Product Manager", "Software Engineer", "Finance Analyst"],
        "curriculum_signal": "Embed pass/fail rubric scoring in every capstone demo so sponsors trust outputs.",
        "source_date": "2026-11-29",
    },
    {
        "trend_id": "trend-hitl",
        "title": "Human-in-the-Loop (HITL) Approval Graphs",
        "category": "Risk & Compliance",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 8.9,
        "recommended_action": "Teach confidence-threshold escalation checkpoints for regulated workflows.",
        "mapped_roles": ["Finance Analyst", "Operations Manager", "HR Business Partner"],
        "curriculum_signal": "Address CISO/Risk objections directly during enterprise pre-sales workshops.",
        "source_date": "2026-12-03",
    },
    {
        "trend_id": "trend-context-eng",
        "title": "Context Engineering & Hybrid Medallion RAG",
        "category": "Data & Retrieval",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 9.0,
        "recommended_action": "Show Bronze→Silver→Gold data curation directly feeding grounded AI assistants.",
        "mapped_roles": ["Software Engineer", "Operations Manager", "Finance Analyst"],
        "curriculum_signal": "Differentiate curriculum by bridging data engineering rigor with GenAI quality.",
        "source_date": "2026-12-07",
    },
    {
        "trend_id": "trend-structured",
        "title": "Schema-Constrained Structured Outputs",
        "category": "Workflow Automation",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 8.7,
        "recommended_action": "Convert free-text prompt packs into Pydantic/JSON-schema contracts.",
        "mapped_roles": ["Software Engineer", "Finance Analyst", "Sales & Pre-Sales Lead"],
        "curriculum_signal": "Unlocks reliable downstream CRM, ERP, and dashboard automation.",
        "source_date": "2026-11-22",
    },
    {
        "trend_id": "trend-finops",
        "title": "LLM FinOps, Model Routing & Cost Guardrails",
        "category": "Cloud Architecture",
        "maturity_stage": "Trial",
        "enterprise_impact_score": 8.5,
        "recommended_action": "Include small-vs-frontier model routing exercises in cloud deployment modules.",
        "mapped_roles": ["Software Engineer", "Product Manager", "Operations Manager"],
        "curriculum_signal": "Helps enterprise buyers forecast token budgets before scaling cohorts.",
        "source_date": "2026-12-10",
    },
    {
        "trend_id": "trend-cua",
        "title": "Computer-Use & Browser Automation Agents",
        "category": "Autonomous Execution",
        "maturity_stage": "Assess",
        "enterprise_impact_score": 7.8,
        "recommended_action": "Demonstrate sandboxed browser workflows for legacy ERP portals without APIs.",
        "mapped_roles": ["Operations Manager", "Sales & Pre-Sales Lead"],
        "curriculum_signal": "High wow-factor pre-sales POC while clearly marking security boundaries.",
        "source_date": "2026-12-12",
    },
    {
        "trend_id": "trend-multiagent",
        "title": "Supervisor-Worker Multi-Agent Orchestration",
        "category": "Agent Architecture",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 9.1,
        "recommended_action": "Keep specialist agents narrowly scoped with explicit state handoffs and traces.",
        "mapped_roles": ["Software Engineer", "Product Manager", "Sales & Pre-Sales Lead"],
        "curriculum_signal": "Core pattern powering executive demos with transparent reasoning traces.",
        "source_date": "2026-12-14",
    },
    {
        "trend_id": "trend-bfsi-mrm",
        "title": "SR 11-7 / RBI Explainable Model Governance & Adverse-Action AI",
        "category": "BFSI Compliance",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 9.6,
        "recommended_action": "Mandate model cards, threshold dollar-impact analysis, and cited adverse-action drafts in BFSI cohorts.",
        "mapped_roles": ["Credit Risk Analyst", "AML & Fraud Investigator", "Finance Analyst"],
        "curriculum_signal": "Directly unlocks Risk & Compliance sign-off in regulated banking deployments.",
        "source_date": "2026-12-16",
    },
    {
        "trend_id": "trend-hybrid-ml-agent",
        "title": "Hybrid Predictive ML + Agentic Explanation Pipelines",
        "category": "Model Engineering",
        "maturity_stage": "Adopt",
        "enterprise_impact_score": 9.3,
        "recommended_action": "Pair deterministic Gold-layer ML scores with LLM narrative agents instead of asking LLMs to score credit risk directly.",
        "mapped_roles": ["Credit Risk Analyst", "Software Engineer", "AML & Fraud Investigator"],
        "curriculum_signal": "Core architectural pattern showcased in the SkillForge Model Lab.",
        "source_date": "2026-12-18",
    },
]

RAW_LEARNING_ASSETS: list[dict[str, Any]] = [
    {
        "asset_id": "asset-prd-redteam",
        "title": "PRD Red-Team & Edge-Case Critic Prompt Pack",
        "asset_type": "Prompt Pack",
        "role": "Product Manager",
        "industry": "Cross-Industry",
        "difficulty": "Intermediate",
        "summary": "Structured critique prompt that audits draft PRDs for missing KPIs, compliance gaps, rollout risks, and ambiguous acceptance criteria.",
        "tags": ["PRD", "Product Discovery", "Risk Review", "Structured Output"],
        "content": """# PRD Red-Team Critic Prompt

## System Role
You are a Principal Product Reviewer and AI Governance Lead at an enterprise organization. Audit the provided Product Requirements Document (PRD) with constructive rigor. Do not rewrite the PRD unless asked—surface blind spots, quantify risk, and propose testable acceptance criteria.

## Inputs
- `{{prd_text}}`
- `{{target_persona}}`
- `{{compliance_context}}` (e.g., SOC2, GDPR, RBI, HIPAA)

## Required Output Format (JSON)
```json
{
  "readiness_score_0_to_10": 0,
  "top_blind_spots": [{"severity": "High|Med|Low", "issue": "", "suggested_fix": ""}],
  "missing_metrics": ["north-star metric, guardrail metric, latency/cost SLA"],
  "ai_failure_modes": ["hallucination", "prompt injection", "stale retrieval"],
  "hitl_checkpoints": ["where a human must approve before side effects"],
  "go_no_go_recommendation": ""
}
```

## Coaching Tip for Facilitators
Ask learners to feed a real sanitized PRD from last quarter and compare the agent's findings against issues discovered post-launch.""",
    },
    {
        "asset_id": "asset-fin-variance-sop",
        "title": "Month-End Variance Narrative Agent SOP",
        "asset_type": "Agent SOP",
        "role": "Finance Analyst",
        "industry": "BFSI & Enterprise Finance",
        "difficulty": "Intermediate",
        "summary": "Step-by-step operating procedure ensuring every AI-generated variance narrative reconciles against source GL lines with zero invented numbers.",
        "tags": ["FP&A", "Audit Trail", "HITL", "Zero-Hallucination"],
        "content": """# Agent SOP: Month-End Variance Commentary

## Purpose
Automate first-draft executive commentary comparing Actuals vs. Budget/Forecast while preserving strict numerical provenance.

## Inputs (Silver/Gold Data Only)
1. Reconciled GL variance extract (`account_id`, `actual`, `budget`, `delta_usd`, `delta_pct`, `source_row_id`).
2. Prior-quarter approved commentary archive (for tone & terminology).

## Agent Guardrails
- **Hard Rule 1**: Every numeric figure in prose must include a `[src:<source_row_id>]` citation.
- **Hard Rule 2**: No arithmetic performed purely in prose—compute all totals and percentages deterministically in Python/SQL upstream.
- **Hard Rule 3**: Flag variances > ±10% AND > $25,000 for mandatory Controller sign-off.

## Escalation Flow
1. Agent produces draft commentary + exceptions table.
2. FP&A Lead verifies flagged items and logs approval timestamp.
3. Approved commentary promoted to Gold reporting layer for Board Pack assembly.""",
    },
    {
        "asset_id": "asset-langgraph-blueprint",
        "title": "4-Agent Pre-Sales Solutioning Workflow Blueprint",
        "asset_type": "Workflow Blueprint",
        "role": "Software Engineer",
        "industry": "Cross-Industry",
        "difficulty": "Advanced",
        "summary": "Declarative state-machine blueprint coordinating Intake, Gold-Layer RAG Retrieval, Curriculum Synthesis, and ROI Storytelling agents.",
        "tags": ["Multi-Agent", "Orchestration", "JSON Blueprint", "RAG"],
        "content": """{
  "workflow_name": "enterprise_upskilling_solution_architect",
  "version": "1.0.0",
  "pattern": "supervisor_sequential_with_guardrails",
  "gold_layer_sources": ["gold_role_benchmarks", "gold_rag_corpus", "gold_landscape_radar"],
  "nodes": [
    {
      "id": "intake_gap_analyst",
      "goal": "Normalize client profile and quantify role readiness gaps from Gold benchmarks",
      "output_schema": "GapAnalysisReport",
      "max_retries": 2
    },
    {
      "id": "curriculum_architect",
      "goal": "Design week-by-week role-embedded modules grounded in RAG citations",
      "depends_on": ["intake_gap_analyst"],
      "output_schema": "RoleCurriculumPlan"
    },
    {
      "id": "asset_lab_builder",
      "goal": "Attach reusable prompt packs, SOPs, and capstone labs per target role",
      "depends_on": ["curriculum_architect"],
      "output_schema": "ReusableAssetBundle"
    },
    {
      "id": "proposal_storyteller",
      "goal": "Translate technical plan into CFO-ready ROI narrative and executive roadmap",
      "depends_on": ["asset_lab_builder"],
      "output_schema": "ExecutiveProposalBrief"
    }
  ],
  "observability": {
    "log_trace_per_step": true,
    "track_latency_ms": true,
    "fallback_mode": "deterministic_mock_provider"
  }
}""",
    },
    {
        "asset_id": "asset-rag-eval-rubric",
        "title": "Enterprise Agent & RAG Capstone Evaluation Rubric",
        "asset_type": "Evaluation Rubric",
        "role": "Software Engineer",
        "industry": "Cross-Industry",
        "difficulty": "Intermediate",
        "summary": "100-point scoring matrix used by program facilitators to grade learner-built prototypes on grounding, safety, workflow fit, and business impact.",
        "tags": ["Evaluations", "Capstone", "Governance", "Facilitator Kit"],
        "content": """# Capstone Evaluation Rubric (100 Points)

| Dimension | Weight | Emerging (1–2) | Proficient (3–4) | Production-Ready (5) |
|---|---:|---|---|---|
| Workflow Relevance | 25% | Generic chatbot disconnected from role | Solves partial real task | Embedded into actual team workflow with measurable baseline |
| Data Grounding & Accuracy | 25% | Relies on unverified model memory | Uses retrieved context with minor misses | Curated Silver/Gold input + inline source citations + zero invented metrics |
| Safety, Risk & HITL | 20% | No approval gate or PII check | Mentions risk qualitatively | Explicit escalation thresholds, PII redaction, and fallback handling |
| Reusability & Assets | 15% | One-off prompt screenshot | Parameterized template | Versioned SOP + JSON schema + facilitator guide |
| Storytelling & ROI | 15% | Technical jargon only | Clear demo flow | Crisp executive narrative linking hours saved & adoption plan |

**Certification Threshold**: ≥ 75/100 overall and no dimension below 50%.""",
    },
    {
        "asset_id": "asset-sales-rfp-pack",
        "title": "RFP Compliance Matrix & Executive Narrative Prompt",
        "asset_type": "Prompt Pack",
        "role": "Sales & Pre-Sales Lead",
        "industry": "B2B SaaS & Services",
        "difficulty": "Beginner",
        "summary": "Converts messy enterprise RFP PDFs into a prioritized requirement checklist, risk flags, and tailored value propositions.",
        "tags": ["RFP", "Pre-Sales", "Executive Storytelling", "Proposal"],
        "content": """# RFP Compliance Matrix Prompt

Analyze the client RFP excerpt `{{rfp_excerpt}}` against our verified product capabilities `{{capability_catalog}}`.

Produce a Markdown table with columns:
1. Requirement ID & Summary
2. Fit Status (`Native` | `Configurable` | `Partner` | `Gap`)
3. Verified Evidence (quote from capability catalog only — never invent features!)
4. Client Value Narrative (1 sentence framed in business outcome terms)
5. SME Follow-up Question (if status is not Native)

Finish with a 3-bullet Executive Win Theme summary tailored for the buyer persona `{{buyer_role}}`.""",
    },
    {
        "asset_id": "asset-hr-mobility-prompt",
        "title": "Bias-Aware Role Upskilling Path Mapper",
        "asset_type": "Prompt Pack",
        "role": "HR Business Partner",
        "industry": "Cross-Industry",
        "difficulty": "Beginner",
        "summary": "Maps existing competency assessments to a 6-week AI upskilling sprint while stripping protected attributes and enforcing objective criteria.",
        "tags": ["L&D", "Skills Taxonomy", "Responsible AI", "Upskilling"],
        "content": """# Bias-Aware Upskilling Path Mapper

## Guardrails
- Ignore name, age, gender, alma mater, or location.
- Base recommendations strictly on observable task skills and target role requirements.

## Input
- Current role & skill scores: `{{skill_matrix}}`
- Target role benchmark: `{{target_benchmark}}`
- Weekly learning budget: `{{hours_per_week}}`

## Output
1. Top 3 skill gaps ranked by business impact.
2. Week-by-week micro-learning plan using workflow-embedded practice (no passive theory).
3. One observable workplace artifact the learner produces by Week 6.
4. Manager check-in questions for coaching adoption.""",
    },
    {
        "asset_id": "asset-ops-hitl-blueprint",
        "title": "SLA Anomaly Triage & Human Approval Blueprint",
        "asset_type": "Workflow Blueprint",
        "role": "Operations Manager",
        "industry": "Logistics & Manufacturing",
        "difficulty": "Intermediate",
        "summary": "Event-driven workflow spec combining automated incident clustering, root-cause summarization, and confidence-gated manager sign-off.",
        "tags": ["Operations", "SLA", "HITL", "Automation"],
        "content": """{
  "workflow_name": "ops_sla_triage_agent",
  "trigger": "sla_breach_event_or_15m_schedule",
  "steps": [
    {"id": "ingest_silver_tickets", "action": "dedupe_and_mask_pii"},
    {"id": "cluster_root_causes", "action": "llm_structured_classification"},
    {"id": "draft_vendor_notice", "action": "template_grounded_generation"},
    {
      "id": "hitl_gate",
      "condition": "estimated_penalty_usd >= 5000 OR confidence < 0.85",
      "action": "route_to_ops_manager_slack_approval"
    },
    {"id": "publish_shift_handover", "action": "write_to_gold_handover_log"}
  ]
}""",
    },
    {
        "asset_id": "asset-case-bfsi",
        "title": "Case Study: BFSI Global Capability Center (350 Learners)",
        "asset_type": "Case Study",
        "role": "Sales & Pre-Sales Lead",
        "industry": "BFSI",
        "difficulty": "Intermediate",
        "summary": "Reference pre-sales proof point showing how role-based Agentic AI sprints cut reporting turnaround by 38% across FP&A and Engineering teams.",
        "tags": ["Case Study", "BFSI", "ROI", "Pre-Sales"],
        "content": """# Client Snapshot: Tier-1 BFSI GCC (Illustrative Reference POC)
- **Cohort**: 350 professionals (140 Engineering, 95 FP&A, 65 Operations, 50 Product).
- **Challenge**: Generic GenAI webinars drove <18% weekly active usage; Risk/Compliance blocked ungrounded tools.
- **Intervention**: 6-week workflow-embedded sprint with Bronze→Silver→Gold sample data sandboxes, HITL SOPs, and gamified rubric quests.
- **Measured Outcomes (90 Days Post-Cohort)**:
  - 76% weekly active adoption of reusable role prompt packs & SOPs.
  - 3.9 avg hours saved/learner/week (validated via time-motion sampling).
  - 38% faster variance commentary turnaround with 100% citation checks.
  - 14 production-ready team workflow prototypes passed Governance Review.""",
    },
    {
        "asset_id": "asset-bfsi-credit-memo",
        "title": "Credit Memo Red-Team & Covenant Risk Prompt Pack",
        "asset_type": "Prompt Pack",
        "role": "Credit Risk Analyst",
        "industry": "BFSI",
        "difficulty": "Intermediate",
        "summary": "Audits corporate or retail credit memos for missing financial covenants, concentration risk, and unsupported repayment assumptions using only Gold feature outputs.",
        "tags": ["BFSI", "Credit Risk", "Covenants", "Model Governance"],
        "content": """# Credit Memo Red-Team Prompt (BFSI Underwriting)

## Hard Governance Rules
- Never calculate or modify PD (Probability of Default), LGD, or DSCR in prose. Quote upstream Gold ML feature store values verbatim with `[feat:<name>]`.
- Surface any missing documentation or unmitigated risk factor explicitly.

## Required Structured Review (JSON)
```json
{
  "recommendation": "Approve | Conditional | Escalate_Credit_Committee | Decline",
  "pd_score_quoted": "exact value from ML model output",
  "top_risk_drivers": ["feature + directional impact"],
  "covenant_gaps": ["missing DSCR/leverage/collateral clause"],
  "adverse_action_reasons": ["plain-language, regulation-safe explanation"],
  "human_approver_required": "Credit Officer | Committee | Chief Risk Officer"
}
```""",
    },
    {
        "asset_id": "asset-bfsi-aml-sop",
        "title": "AML / KYC Alert Disposition & SAR Narrative Agent SOP",
        "asset_type": "Agent SOP",
        "role": "AML & Fraud Investigator",
        "industry": "BFSI",
        "difficulty": "Advanced",
        "summary": "Standard operating procedure governing automated SAR (Suspicious Activity Report) first drafts, PII masking, and mandatory L2 Investigator sign-off.",
        "tags": ["BFSI", "AML", "KYC", "SAR", "HITL"],
        "content": """# Agent SOP: AML Alert Disposition & SAR Drafting

## Pipeline Inputs (Silver/Gold Only)
1. Deduplicated transaction alert summary (`alert_id`, `risk_score`, `rule_hits`, `window_days`).
2. Masked customer profile (account numbers tokenized before LLM inference).
3. Historical typology reference chunks from Gold compliance corpus.

## Guardrails
- **Zero Auto-Filing**: Agent may draft SAR prose ONLY; filing requires L2 AML Investigator cryptographic/logged approval.
- **Evidence Provenance**: Every transaction claim must cite `[txn:<id>]` or `[alert:<alert_id>]`.
- **Bias & Protected Class Filter**: Strip nationality, gender, religion, or non-behavioral proxies from narrative logic.

## Escalation Matrix
- Alert ML score >= 0.78 OR PEP/Sanctions hit -> Mandatory L2 + Compliance Officer review within 4 hours.""",
    },
    {
        "asset_id": "asset-bfsi-hybrid-ml-blueprint",
        "title": "Hybrid Credit ML Scoring + LLM Explanation Blueprint",
        "asset_type": "Workflow Blueprint",
        "role": "Credit Risk Analyst",
        "industry": "BFSI",
        "difficulty": "Advanced",
        "summary": "Declarative blueprint combining Bronze->Silver->Gold feature engineering, calibrated Logistic Regression PD scoring, cost-sensitive thresholding, and auditable GenAI narratives.",
        "tags": ["BFSI", "Model Building", "Explainability", "SR 11-7"],
        "content": """{
  "workflow_name": "bfsi_hybrid_credit_scoring_and_explanation",
  "pattern": "deterministic_ml_score_plus_grounded_llm_explainer",
  "data_layers": {
    "bronze": "data/bronze/bfsi_loans_raw.jsonl",
    "silver": "data/silver/bfsi_loans_clean.jsonl",
    "gold_features": "gold_bfsi_features"
  },
  "model": {
    "algorithm": "l2_logistic_regression_batch_gd",
    "split": "stratified_75_train_25_test",
    "monitored_metrics": ["roc_auc", "precision", "recall", "f1", "brier_score"],
    "threshold_policy": "optimize_expected_fp_vs_fn_dollar_loss"
  },
  "genai_layer": {
    "allowed_tasks": ["credit_committee_summary", "adverse_action_draft"],
    "prohibited_tasks": ["overriding_pd_score", "inventing_financial_ratios"],
    "hitl_band": [0.32, 0.62]
  }
}""",
    },
]

RAW_GAMIFIED_QUESTS: list[dict[str, Any]] = [
    {
        "quest_id": "quest-pm-intake",
        "title": "Mission 01: Tame the Ambiguous Stakeholder Request",
        "role": "Product Manager",
        "difficulty": "Beginner",
        "xp_reward": 200,
        "badge_name": "Workflow Scoper",
        "scenario": "A VP asks: 'Just put an AI chatbot on all our customer PDFs by next Friday.' Draft a concise agent-scoping prompt or brief that redirects this into a measurable, safe, workflow-embedded solution.",
        "objective": "Include: (1) target user & workflow, (2) measurable success KPI, (3) grounding/data source, (4) at least one guardrail or human-in-the-loop check, and (5) structured output format.",
        "sample_hint": "Define the exact decision the user needs to make, specify citation rules from curated Silver/Gold docs, propose a pass/fail eval metric, and add human review for high-risk answers.",
        "rubric": [
            {"criterion": "Workflow & User Clarity", "weight": 25, "keywords": ["user", "workflow", "role", "task", "decision", "stakeholder", "support", "analyst"]},
            {"criterion": "Data Grounding & Citations", "weight": 25, "keywords": ["source", "citation", "cite", "rag", "ground", "gold", "silver", "document", "pdf", "retrieved"]},
            {"criterion": "Safety & Human-in-the-Loop", "weight": 25, "keywords": ["human", "hitl", "review", "approval", "escalat", "guardrail", "pii", "compliance", "hallucinat", "fallback"]},
            {"criterion": "KPIs & Structured Output", "weight": 25, "keywords": ["kpi", "metric", "eval", "accuracy", "json", "schema", "latency", "hours", "score", "format"]},
        ],
    },
    {
        "quest_id": "quest-swe-medallion",
        "title": "Mission 02: Design a Grounded RAG Data Pipeline Spec",
        "role": "Software Engineer",
        "difficulty": "Intermediate",
        "xp_reward": 300,
        "badge_name": "Medallion Architect",
        "scenario": "Your enterprise RAG bot hallucinates outdated HR policies and leaks duplicate chunks. Write a concise pipeline remediation plan using Bronze, Silver, and Gold layers plus evaluation checks.",
        "objective": "Cover raw ingestion (Bronze), deduplication/PII/validation (Silver), business-ready indexing & metadata (Gold), and regression eval metrics.",
        "sample_hint": "Describe schema checks, chunking with effective_date metadata, dedupe hash keys, PII masking before embedding, and an automated golden-set recall/faithfulness test.",
        "rubric": [
            {"criterion": "Bronze/Silver/Gold Separation", "weight": 30, "keywords": ["bronze", "silver", "gold", "ingest", "raw", "clean", "curat", "medallion"]},
            {"criterion": "Dedupe, PII & Metadata Filtering", "weight": 25, "keywords": ["dedup", "pii", "mask", "schema", "metadata", "date", "version", "validat", "chunk"]},
            {"criterion": "Hybrid Retrieval & Citations", "weight": 25, "keywords": ["rag", "hybrid", "bm25", "vector", "embedding", "retriev", "citation", "index", "filter"]},
            {"criterion": "Evals & Observability", "weight": 20, "keywords": ["eval", "test", "recall", "faithfulness", "metric", "trace", "log", "monitor", "latency", "cost"]},
        ],
    },
    {
        "quest_id": "quest-fin-variance",
        "title": "Mission 03: Zero-Hallucination Variance Agent Prompt",
        "role": "Finance Analyst",
        "difficulty": "Intermediate",
        "xp_reward": 250,
        "badge_name": "Audit-Ready Promptsmith",
        "scenario": "Write a system prompt for an FP&A variance commentary agent that explains Actuals vs. Budget deviations for the CFO without ever inventing a calculation.",
        "objective": "Prevent prose math hallucinations, enforce inline row citations, return structured output, and escalate material variances to a human Controller.",
        "sample_hint": "Instruct the LLM to quote pre-computed SQL/Python deltas verbatim, tag every number with [src:row_id], output JSON or table, and flag variances >10% for Controller approval.",
        "rubric": [
            {"criterion": "Deterministic Math Control", "weight": 30, "keywords": ["compute", "python", "sql", "pre-computed", "calculate", "exact", "never invent", "no math", "verbatim", "actual", "budget"]},
            {"criterion": "Source Citation Mandate", "weight": 25, "keywords": ["cit", "src", "source", "row", "gl", "id", "trace", "audit", "evidence"]},
            {"criterion": "Escalation Threshold / HITL", "weight": 25, "keywords": ["threshold", "escalat", "controller", "human", "approval", "review", "flag", "%", "material", "sign-off"]},
            {"criterion": "Structured Output Contract", "weight": 20, "keywords": ["json", "table", "schema", "format", "bullet", "executive", "cfo", "summary"]},
        ],
    },
    {
        "quest_id": "quest-sales-story",
        "title": "Mission 04: Executive Pitch — Defend ROI to the CFO",
        "role": "Sales & Pre-Sales Lead",
        "difficulty": "Advanced",
        "xp_reward": 350,
        "badge_name": "Enterprise Storyteller",
        "scenario": "A prospective CHRO loves your GenAI workshops, but the CFO asks: 'Why pay for role-based agentic upskilling instead of giving everyone a $20 chat license?' Draft your 4–6 sentence executive response.",
        "objective": "Contrast passive license access vs. workflow-embedded adoption, quantify ROI (hours saved, adoption rate, payback), highlight governance/risk reduction, and offer a measurable 6-week pilot.",
        "sample_hint": "Acknowledge the license cost, explain the adoption gap (~15% active without role workflows), cite concrete hours saved × loaded cost, mention HITL compliance guardrails, and propose a bounded 6-week POC with clear KPIs.",
        "rubric": [
            {"criterion": "Adoption Gap Insight", "weight": 25, "keywords": ["adoption", "license", "generic", "workflow", "role", "usage", "habit", "active", "enablement"]},
            {"criterion": "Quantified ROI Framing", "weight": 30, "keywords": ["roi", "hours", "cost", "payback", "saved", "productivity", "revenue", "value", "percent", "%", "$"]},
            {"criterion": "Risk & Governance Assurance", "weight": 20, "keywords": ["governance", "risk", "compliance", "security", "audit", "hallucinat", "guardrail", "data", "safe"]},
            {"criterion": "Concrete Pilot Call-to-Action", "weight": 25, "keywords": ["pilot", "poc", "week", "measure", "kpi", "cohort", "benchmark", "baseline", "sprint"]},
        ],
    },
    {
        "quest_id": "quest-bfsi-adverse",
        "title": "Mission 05: Defend an ML Credit Decision with Auditable GenAI",
        "role": "Credit Risk Analyst",
        "difficulty": "Advanced",
        "xp_reward": 350,
        "badge_name": "Fair-Lending Architect",
        "scenario": "Your bank's Gold-layer PD model flags a loan application at 0.68 default risk (above the 0.45 threshold) driven by high DTI (0.52), 2 missed payments, and 88% credit utilization. Draft a regulator-ready explanation policy or agent prompt ensuring zero hallucinated metrics and safe human escalation.",
        "objective": "Specify: (1) quoting ML PD & feature drivers verbatim, (2) excluding protected attributes for fairness, (3) plain-language adverse-action reason codes, (4) threshold-based HITL escalation band, and (5) audit logging.",
        "sample_hint": "Keep numeric scoring strictly inside the ML model, forbid prose recalculation, cite feature names directly, strip demographics/protected attributes, route borderline scores (0.32–0.62) to a human underwriter, and log every prompt/output.",
        "rubric": [
            {"criterion": "Deterministic ML Separation", "weight": 25, "keywords": ["model", "pd", "score", "verbatim", "ml", "feature", "dti", "utilization", "never override", "quote"]},
            {"criterion": "Fairness & Protected Attributes", "weight": 25, "keywords": ["fair", "bias", "protected", "demographic", "gender", "age", "exclude", "strip", "equal", "compliance", "rbi"]},
            {"criterion": "Plain-Language Adverse Action", "weight": 25, "keywords": ["adverse", "reason", "plain", "customer", "explain", "missed", "payment", "debt", "clear"]},
            {"criterion": "HITL Escalation & Audit Trail", "weight": 25, "keywords": ["human", "underwriter", "hitl", "escalat", "review", "threshold", "log", "audit", "committee", "band"]},
        ],
    },
]

SEEDED_LEADERBOARD_ATTEMPTS: list[dict[str, Any]] = [
    {
        "attempt_id": "seed-att-1",
        "quest_id": "quest-swe-medallion",
        "learner_name": "Priya Nair",
        "learner_role": "Software Engineer",
        "total_score": 92,
        "xp_awarded": 300,
        "badge_earned": "Medallion Architect",
    },
    {
        "attempt_id": "seed-att-2",
        "quest_id": "quest-sales-story",
        "learner_name": "Rohan Kulkarni",
        "learner_role": "Sales & Pre-Sales Lead",
        "total_score": 88,
        "xp_awarded": 350,
        "badge_earned": "Enterprise Storyteller",
    },
    {
        "attempt_id": "seed-att-3",
        "quest_id": "quest-pm-intake",
        "learner_name": "Meera Iyer",
        "learner_role": "Product Manager",
        "total_score": 84,
        "xp_awarded": 200,
        "badge_earned": "Workflow Scoper",
    },
]
