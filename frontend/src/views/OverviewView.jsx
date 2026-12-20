import React, { useEffect, useState } from 'react';
import { ArrowRight, CheckCircle2, Layers } from 'lucide-react';
import { api } from '../api';

const JD_MAPPING = [
  {
    requirement: 'Role-based GenAI & Agentic AI learning programs',
    module: 'Solution Studio',
    tab: 'studio',
    detail: '4-agent orchestrator builds week-by-week workflow-embedded sprints for 6 enterprise roles.',
  },
  {
    requirement: 'Reusable learning assets participants apply directly',
    module: 'Reusable Assets',
    tab: 'assets',
    detail: 'Filterable Prompt Packs, Agent SOPs, JSON Blueprints & Rubrics auto-indexed into Gold RAG.',
  },
  {
    requirement: 'Pre-sales POCs, demos & executive proposal narratives',
    module: 'Proposal & ROI',
    tab: 'proposal',
    detail: 'Interactive ROI calculator + print-ready client proposal generator backed by Gold benchmarks.',
  },
  {
    requirement: 'Gamified experiences that drive hands-on learning',
    module: 'Gamified Lab',
    tab: 'arcade',
    detail: 'Timed role missions scored by a weighted rubric evaluator with XP, badges & leaderboard.',
  },
  {
    requirement: 'Stay current with evolving AI landscape & feed roadmap',
    module: 'Data & RAG Pipeline',
    tab: 'pipeline',
    detail: 'Bronze → Silver → Gold medallion lakehouse + live AI Landscape Radar & BM25 retrieval tester.',
  },
  {
    requirement: 'Model building, evaluation & regulated BFSI explainability',
    module: 'BFSI Model Lab',
    tab: 'model',
    detail: 'Gold feature store (600 loans) → L2 Logistic Regression (AUC, F1, dollar loss) → auditable GenAI memo.',
  },
];

export default function OverviewView({ onNavigate }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .overview()
      .then(setData)
      .catch((err) => setError(err.message));
  }, []);

  const m = data?.metrics;

  return (
    <div className="stack-lg">
      <div className="page-header">
        <div>
          <h1 className="page-title">Enterprise GenAI &amp; Agentic Learning Studio</h1>
          <p className="page-subtitle">
            A full-stack pre-sales and upskilling product that connects a Bronze→Silver→Gold data
            pipeline to multi-agent curriculum design, reusable role assets, ROI proposals, and
            gamified hands-on evaluation.
          </p>
        </div>
        <div className="row-wrap">
          <button
            id="cta-launch-studio"
            className="btn btn-primary"
            onClick={() => onNavigate('studio')}
          >
            Launch Solution Studio <ArrowRight size={15} />
          </button>
          <button
            id="cta-inspect-pipeline"
            className="btn btn-secondary"
            onClick={() => onNavigate('pipeline')}
          >
            <Layers size={15} /> Inspect Data Pipeline
          </button>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-4">
        <div className="kpi-card">
          <div className="kpi-label">Gold Role Benchmarks</div>
          <div className="kpi-value">{m ? m.roles_benchmarked : '—'}</div>
          <div className="kpi-hint">Avg readiness {m ? `${m.avg_readiness_score}/100` : '…'}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Reusable Assets</div>
          <div className="kpi-value">{m ? m.reusable_assets : '—'}</div>
          <div className="kpi-hint">{m ? `${m.rag_chunks_indexed} Gold RAG chunks indexed` : '…'}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Avg Weekly Savings</div>
          <div className="kpi-value">{m ? `${m.avg_hours_saved_weekly}h` : '—'}</div>
          <div className="kpi-hint">Est. per active learner across tracks</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Radar “Adopt” Signals</div>
          <div className="kpi-value">{m ? m.radar_adopt_signals : '—'}</div>
          <div className="kpi-hint">
            {m ? `${m.programs_generated} programs · ${m.proposals_generated} proposals` : '…'}
          </div>
        </div>
      </div>

      <div className="grid-2">
        <section className="surface">
          <div className="row-between" style={{ marginBottom: '12px' }}>
            <div>
              <h2 className="card-title">Role Automation Opportunity (Gold Layer)</h2>
              <p className="card-desc" style={{ marginBottom: 0 }}>
                Baseline AI readiness vs. workflow automation potential across benchmarked functions.
              </p>
            </div>
            {data?.latest_pipeline_run && (
              <span className="tag tag-teal mono">
                DQ {data.latest_pipeline_run.quality_score_pct}%
              </span>
            )}
          </div>
          <div className="stack-md" style={{ marginTop: '14px' }}>
            {(data?.role_snapshot || []).map((role) => (
              <div key={role.role_id}>
                <div className="row-between" style={{ marginBottom: '5px', fontSize: '13px', flexWrap: 'nowrap' }}>
                  <span style={{ fontWeight: 600, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {role.role_name}
                  </span>
                  <span className="muted mono" style={{ fontSize: '11.5px', whiteSpace: 'nowrap', flexShrink: 0 }}>
                    {role.ai_readiness_avg}/100 · {role.automation_potential_pct}% · {role.est_hours_saved_weekly}h/wk
                  </span>
                </div>
                <div className="bar-track">
                  <div
                    className="bar-fill"
                    style={{ width: `${Math.min(100, role.automation_potential_pct * 1.4)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </section>

        <section className="surface">
          <h2 className="card-title">End-to-End Architecture Flow</h2>
          <p className="card-desc">
            Every enterprise recommendation traces back to curated Gold-layer tables—zero ungrounded chatbot output.
          </p>
          <div className="stack-sm">
            {[
              {
                tag: 'Bronze',
                cls: 'tag-warm',
                text: 'Raw immutable JSONL snapshots: role taxonomies, landscape radar trends, reusable assets, quest rubrics.',
              },
              {
                tag: 'Silver',
                cls: 'tag-navy',
                text: 'Schema validation, whitespace/casing normalization, primary-key deduplication & PII-safe formatting.',
              },
              {
                tag: 'Gold',
                cls: 'tag-teal',
                text: 'SQLite analytics tables, BM25-indexed RAG chunks, and enterprise_kpis.json serving layer.',
              },
              {
                tag: 'Agents',
                cls: 'tag-gold',
                text: '4 sequential specialists with traceable tool calls, latency metrics, and pluggable cloud LLMs.',
              },
            ].map((step) => (
              <div
                key={step.tag}
                className="surface-subtle"
                style={{ display: 'flex', gap: '12px', alignItems: 'flex-start' }}
              >
                <span className={`tag ${step.cls}`} style={{ minWidth: '62px', justifyContent: 'center' }}>
                  {step.tag}
                </span>
                <span style={{ fontSize: '13px', color: 'var(--ink-secondary)' }}>{step.text}</span>
              </div>
            ))}
          </div>
        </section>
      </div>

      <section className="surface">
        <h2 className="card-title">Role &amp; Product Capability Matrix</h2>
        <p className="card-desc">
          Direct alignment between enterprise GenAI/Agentic AI upskilling requirements and working features in this app.
        </p>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Business Capability</th>
                <th>Module</th>
                <th>Working Implementation</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {JD_MAPPING.map((row) => (
                <tr key={row.tab}>
                  <td style={{ fontWeight: 600 }}>
                    <span style={{ display: 'flex', alignItems: 'flex-start', gap: '8px' }}>
                      <CheckCircle2 size={15} color="#0f5c4d" style={{ flexShrink: 0, marginTop: '3px' }} />
                      <span>{row.requirement}</span>
                    </span>
                  </td>
                  <td>
                    <span className="tag tag-navy">{row.module}</span>
                  </td>
                  <td className="secondary">{row.detail}</td>
                  <td style={{ textAlign: 'right' }}>
                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={() => onNavigate(row.tab)}
                    >
                      Open
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
