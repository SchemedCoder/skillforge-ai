# SkillForge AI — Enterprise GenAI & Agentic Learning Studio

An end-to-end **full-stack GenAI, Agentic AI & Data Pipeline product** engineered around the **Enterprise Learning & Products (GenAI / Agentic AI Specialist)** role — uniting executive pre-sales storytelling with production data-engineering rigor (**Bronze → Silver → Gold medallion pipeline**, **BM25 RAG grounding**, **4-agent orchestrator**, **gamified rubric evaluation**, and **single-container Azure/AWS deployment**).

---

## Why This Project Stands Out

Most portfolio projects build a thin chatbot wrapper. **SkillForge AI** bridges the exact gap between:
- **Techno-Functional Product & Pre-Sales Manager**: Role-based curriculum design, reusable enterprise assets, live interactive POC demos, ROI modeling, executive proposal generation, and gamified hands-on missions.
- **Full-Stack AI & Data Engineer**: Raw → clean/deduped → curated medallion pipeline (`data/bronze` → `data/silver` → `data/gold`), automated data quality scoring, incremental Gold-layer RAG indexing, structured multi-agent execution traces, provider-agnostic LLM switching (`mock` | `openai` | `azure_openai` | `aws_bedrock`), pytest suite, and minimal cloud deployment.

---

## JD-to-Feature Mapping

| Job Requirement | Implemented Module | Key Technical Capability |
|---|---|---|
| Role-based GenAI & Agentic AI learning programs | **Solution Studio** | 4-agent workflow builds customized week-by-week sprints across 9 enterprise & BFSI roles |
| Build reusable learning assets participants apply directly | **Reusable Assets** | 11+ Prompt Packs, Agent SOPs (incl. AML/SAR & Credit Memo), JSON Blueprints & Rubrics; auto-indexed into Gold RAG |
| Product demos, POCs & pre-sales solutioning | **Solution Studio + Overview** | Live client discovery intake + transparent agent tool-call trace + latency metrics |
| Proposal development & client narratives | **Proposal & ROI** | Interactive ROI sliders (adoption, hours saved, loaded cost) + printable Markdown/PDF executive brief |
| Gamified hands-on learning experiences | **Gamified Lab** | 5 timed role missions (incl. BFSI fair-lending explanation) scored by weighted rubric evaluator with XP & badges |
| Track evolving GenAI/Agentic AI landscape | **Data & RAG Pipeline** | 10 live AI Landscape Radar signals (`Adopt`/`Trial`/`Assess`, incl. SR 11-7 / RBI) mapped into curricula |
| Model building & BFSI risk explainability | **BFSI Model Lab** | 600-loan Bronze→Silver→Gold feature store, L2 Logistic Regression (ROC-AUC, F1, confusion matrix, FP/FN $ loss), Model Card & grounded GenAI adverse-action memo |
| Data pipelines & Gold layer | **Medallion Lakehouse** | JSONL Bronze → validated/deduped Silver → SQLite Gold tables + `enterprise_kpis.json` + BM25 RAG tester |

---

## Architecture

```text
Raw Enterprise Snapshots (JSONL)
        │
        ▼
  [ Bronze Layer ]  data/bronze/*.jsonl         (immutable raw inputs incl. intentional dup)
        │  schema checks, casing normalization, deduplication
        ▼
  [ Silver Layer ]  data/silver/*_clean.jsonl   (validated & deduplicated records)
        │  KPI aggregation, RAG chunking, keyword extraction
        ▼
  [  Gold Layer  ]  data/gold/skillforge_gold.db + enterprise_kpis.json
        │
        ├──▶ BM25 Hybrid Retriever (gold_rag_corpus)
        ├──▶ 4-Agent Orchestrator (Gap Analyst → Curriculum → Assets/Labs → Storyteller)
        ├──▶ Gamified Rubric Evaluator (XP, badges, cohort leaderboard)
        └──▶ FastAPI REST API + React/Vite Editorial UI (Single Container on :8000)
```

---

## Run Locally (Two Fast Options)

### Option 1: Direct Dev Mode (Backend + Frontend)
```bash
# Terminal 1: FastAPI backend (runs medallion pipeline automatically on startup)
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000

# Terminal 2: React/Vite frontend
cd frontend
npm install
npm run dev
```
Open **http://localhost:5173** (API docs at **http://localhost:8000/docs**).

### Option 2: Single Container (Production Parity)
```bash
docker compose up --build
```
Open **http://localhost:8000**.

---

## Switching From Free Offline Demo to Live Cloud LLM

Out of the box, `LLM_PROVIDER=mock` runs deterministically with **zero API keys and zero cost**. Switch providers anytime via `.env` or container environment variables:

- **Azure OpenAI**: `LLM_PROVIDER=azure_openai` + `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT`
- **AWS Bedrock**: `LLM_PROVIDER=aws_bedrock` + `AWS_REGION`, `AWS_BEDROCK_MODEL_ID` (uncomment `boto3` in `backend/requirements.txt`)
- **OpenAI**: `LLM_PROVIDER=openai` + `OPENAI_API_KEY`, `OPENAI_MODEL`

---

## Minimal Cloud Deployment

Both deployment options package the **React SPA + FastAPI API + Gold Layer** into **one container** to minimize cost and operational overhead:

- **Azure (recommended for lowest credit burn — scales to zero)**: See [`deploy/azure/README.md`](deploy/azure/README.md) (`./deploy/azure/deploy.sh`)
- **AWS (App Runner + optional Bedrock IAM role)**: See [`deploy/aws/README.md`](deploy/aws/README.md) (`./deploy/aws/deploy.sh`)

---

## Run Automated Tests

```bash
.venv/bin/pytest backend/tests/test_app.py -v
```

Covers Bronze→Silver deduplication, Gold RAG retrieval, 4-agent program generation, proposal/ROI calculation, custom asset incremental indexing, and gamified rubric scoring + leaderboard updates.
