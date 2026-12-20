import React, { useEffect, useState } from 'react';
import { Play, FileSpreadsheet, CheckCircle2, Sparkles } from 'lucide-react';
import { api } from '../api';

const AVAILABLE_ROLES = [
  'Product Manager',
  'Software Engineer',
  'Finance Analyst',
  'Credit Risk Analyst',
  'AML & Fraud Investigator',
  'Relationship Manager',
  'HR Business Partner',
  'Sales & Pre-Sales Lead',
  'Operations Manager',
];

const INITIAL_FORM = {
  client_name: 'Horizon BFSI Global Center',
  industry: 'BFSI',
  team_size: 160,
  maturity_level: 'Emerging',
  target_roles: ['Finance Analyst', 'Software Engineer', 'Product Manager'],
  primary_goals: 'Automate month-end variance narratives, ship governed RAG pipelines, reduce shadow AI risk',
  compliance_notes: 'SOC2 / RBI alignment, zero PII in external prompts, mandatory HITL approval gates',
  duration_weeks: 6,
  avg_hourly_cost_usd: 70,
};

export default function StudioView({ onSendToProposal }) {
  const [form, setForm] = useState(INITIAL_FORM);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    api
      .listPrograms()
      .then((rows) => {
        setHistory(rows);
        if (rows.length > 0 && !result) {
          setResult(rows[0].output);
        }
      })
      .catch(() => {});
  }, []);

  const toggleRole = (role) => {
    setForm((prev) => {
      const exists = prev.target_roles.includes(role);
      if (exists && prev.target_roles.length === 1) return prev;
      return {
        ...prev,
        target_roles: exists
          ? prev.target_roles.filter((r) => r !== role)
          : [...prev.target_roles, role],
      };
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const payload = {
        client_name: form.client_name,
        industry: form.industry,
        team_size: Number(form.team_size),
        maturity_level: form.maturity_level,
        target_roles: form.target_roles,
        primary_goals: form.primary_goals
          .split(',')
          .map((g) => g.trim())
          .filter(Boolean),
        compliance_notes: form.compliance_notes,
        duration_weeks: Number(form.duration_weeks),
        avg_hourly_cost_usd: Number(form.avg_hourly_cost_usd),
      };
      const generated = await api.generateProgram(payload);
      setResult(generated);
      const updated = await api.listPrograms();
      setHistory(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="stack-lg">
      <div className="page-header">
        <div>
          <h1 className="page-title">Multi-Agent Solution Studio</h1>
          <p className="page-subtitle">
            Customize a client brief and run the 4-agent workflow live during pre-sales discovery:
            Gap Analyst → Curriculum Architect → Assets &amp; Lab Builder → Executive Storyteller.
          </p>
        </div>
        {result && (
          <button
            id="btn-send-to-proposal"
            className="btn btn-primary"
            onClick={() => onSendToProposal(result)}
          >
            <FileSpreadsheet size={15} /> Turn Into Executive Proposal
          </button>
        )}
      </div>

      <div className="split-layout">
        <form className="surface stack-md" onSubmit={handleSubmit}>
          <div>
            <h2 className="card-title">Client Discovery Intake</h2>
            <p className="card-desc" style={{ marginBottom: 0 }}>
              Drives Gold-layer retrieval and customized sprint design.
            </p>
          </div>

          <div className="field">
            <label htmlFor="client-name">Client Organization</label>
            <input
              id="client-name"
              className="input"
              value={form.client_name}
              onChange={(e) => setForm({ ...form, client_name: e.target.value })}
              required
            />
          </div>

          <div className="grid-2" style={{ gap: '12px' }}>
            <div className="field">
              <label htmlFor="industry">Industry</label>
              <select
                id="industry"
                className="select"
                value={form.industry}
                onChange={(e) => setForm({ ...form, industry: e.target.value })}
              >
                <option>BFSI</option>
                <option>IT Services &amp; SaaS</option>
                <option>Healthcare &amp; Pharma</option>
                <option>Manufacturing &amp; Logistics</option>
                <option>Retail &amp; CPG</option>
                <option>Telecom</option>
              </select>
            </div>
            <div className="field">
              <label htmlFor="maturity">AI Maturity</label>
              <select
                id="maturity"
                className="select"
                value={form.maturity_level}
                onChange={(e) => setForm({ ...form, maturity_level: e.target.value })}
              >
                <option>Foundational</option>
                <option>Emerging</option>
                <option>Scaling</option>
                <option>Advanced</option>
              </select>
            </div>
          </div>

          <div className="grid-2" style={{ gap: '12px' }}>
            <div className="field">
              <label htmlFor="team-size">Cohort Size</label>
              <input
                id="team-size"
                type="number"
                min="5"
                max="100000"
                className="input"
                value={form.team_size}
                onChange={(e) => setForm({ ...form, team_size: e.target.value })}
              />
            </div>
            <div className="field">
              <label htmlFor="duration-weeks">Sprint Weeks</label>
              <input
                id="duration-weeks"
                type="number"
                min="2"
                max="12"
                className="input"
                value={form.duration_weeks}
                onChange={(e) => setForm({ ...form, duration_weeks: e.target.value })}
              />
            </div>
          </div>

          <div className="field">
            <label>Target Role Tracks ({form.target_roles.length} selected)</label>
            <div className="chip-grid">
              {AVAILABLE_ROLES.map((role) => (
                <button
                  type="button"
                  key={role}
                  className={`chip-btn ${form.target_roles.includes(role) ? 'selected' : ''}`}
                  onClick={() => toggleRole(role)}
                >
                  {role}
                </button>
              ))}
            </div>
          </div>

          <div className="field">
            <label htmlFor="hourly-cost">Avg Loaded Hourly Cost (USD)</label>
            <input
              id="hourly-cost"
              type="number"
              min="10"
              max="500"
              className="input"
              value={form.avg_hourly_cost_usd}
              onChange={(e) => setForm({ ...form, avg_hourly_cost_usd: e.target.value })}
            />
          </div>

          <div className="field">
            <label htmlFor="goals">Primary Outcomes (comma-separated)</label>
            <textarea
              id="goals"
              className="textarea"
              style={{ minHeight: '72px' }}
              value={form.primary_goals}
              onChange={(e) => setForm({ ...form, primary_goals: e.target.value })}
            />
          </div>

          <div className="field">
            <label htmlFor="compliance">Compliance &amp; Governance Constraints</label>
            <textarea
              id="compliance"
              className="textarea"
              style={{ minHeight: '64px' }}
              value={form.compliance_notes}
              onChange={(e) => setForm({ ...form, compliance_notes: e.target.value })}
            />
          </div>

          {error && <div className="alert alert-error">{error}</div>}

          <button
            id="btn-run-orchestrator"
            type="submit"
            className="btn btn-primary"
            disabled={loading}
          >
            <Play size={15} />
            {loading ? 'Running 4-Agent Orchestrator…' : 'Generate Tailored Program'}
          </button>

          {history.length > 0 && (
            <>
              <hr className="divider" />
              <div>
                <div className="kpi-label" style={{ marginBottom: '8px' }}>Recent Client Runs</div>
                <div className="stack-sm">
                  {history.slice(0, 4).map((item) => (
                    <button
                      type="button"
                      key={item.program_id}
                      className="btn btn-secondary btn-sm"
                      style={{ justifyContent: 'space-between', width: '100%' }}
                      onClick={() => setResult(item.output)}
                    >
                      <span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {item.client_name}
                      </span>
                      <span className="muted mono" style={{ fontSize: '11px' }}>
                        {item.team_size}p
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            </>
          )}
        </form>

        <div className="stack-md">
          {!result ? (
            <div className="surface" style={{ padding: '48px 32px', textAlign: 'center' }}>
              <Sparkles size={28} color="#0f5c4d" style={{ marginBottom: '12px' }} />
              <h2 className="card-title">Ready to architect an enterprise upskilling sprint</h2>
              <p className="secondary" style={{ maxWidth: '460px', margin: '8px auto 0' }}>
                Configure a client profile on the left and click Generate to watch the 4-agent
                pipeline pull Gold-layer benchmarks, design a workflow-embedded curriculum, attach
                reusable assets, and quantify ROI.
              </p>
            </div>
          ) : (
            <>
              <section className="surface">
                <div className="row-between" style={{ marginBottom: '10px' }}>
                  <div>
                    <h2 className="card-title" style={{ fontSize: '18px' }}>
                      {result.client_name}
                    </h2>
                    <div className="row-wrap" style={{ marginTop: '4px' }}>
                      <span className="tag tag-navy">{result.industry}</span>
                      <span className="tag tag-teal">{result.team_size} learners</span>
                      <span className="tag">{result.duration_weeks} weeks</span>
                      <span className="tag tag-gold">{result.maturity_level}</span>
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div className="kpi-label">Projected ROI</div>
                    <div
                      style={{
                        fontFamily: 'var(--font-serif)',
                        fontSize: '26px',
                        color: 'var(--accent-primary)',
                        fontWeight: 600,
                      }}
                    >
                      {result.roi_projection?.roi_pct}%
                    </div>
                    <div className="muted mono" style={{ fontSize: '11.5px' }}>
                      Payback {result.roi_projection?.payback_weeks} wks
                    </div>
                  </div>
                </div>
                <p style={{ color: 'var(--ink-primary)', fontSize: '14.5px', lineHeight: 1.65 }}>
                  {result.executive_narrative}
                </p>
                <div className="grid-3" style={{ marginTop: '16px' }}>
                  <div className="surface-subtle">
                    <div className="kpi-label">Adjusted Readiness</div>
                    <div style={{ fontSize: '20px', fontWeight: 700, marginTop: '2px' }}>
                      {result.adjusted_readiness_score} / 100
                    </div>
                    <div className="muted" style={{ fontSize: '12px' }}>
                      Gap: {result.readiness_gap_pts} pts
                    </div>
                  </div>
                  <div className="surface-subtle">
                    <div className="kpi-label">Annual Value Created</div>
                    <div style={{ fontSize: '20px', fontWeight: 700, marginTop: '2px' }}>
                      ${result.roi_projection?.annual_value_usd?.toLocaleString()}
                    </div>
                    <div className="muted" style={{ fontSize: '12px' }}>
                      {result.roi_projection?.annual_hours_saved?.toLocaleString()} hrs/yr reclaimed
                    </div>
                  </div>
                  <div className="surface-subtle">
                    <div className="kpi-label">Inference Mode</div>
                    <div className="mono" style={{ fontSize: '12px', fontWeight: 600, marginTop: '6px' }}>
                      {result.provider_used}
                    </div>
                  </div>
                </div>
              </section>

              <section className="surface">
                <h3 className="card-title">Multi-Agent Execution Trace</h3>
                <p className="card-desc">
                  Transparent tool invocations and reasoning stages for technical &amp; CISO buyer walkthroughs.
                </p>
                <div>
                  {(result.agent_trace || []).map((step) => (
                    <div className="trace-item" key={step.step}>
                      <div className="trace-num">{step.step}</div>
                      <div>
                        <div className="row-wrap" style={{ marginBottom: '2px' }}>
                          <strong style={{ fontSize: '13.5px' }}>{step.agent}</strong>
                          {(step.tools_used || []).map((tool) => (
                            <span key={tool} className="tag mono" style={{ fontSize: '10.5px' }}>
                              {tool}
                            </span>
                          ))}
                        </div>
                        <div className="secondary" style={{ fontSize: '13px' }}>{step.summary}</div>
                      </div>
                      <span className="muted mono" style={{ fontSize: '11.5px' }}>
                        {step.latency_ms} ms
                      </span>
                    </div>
                  ))}
                </div>
              </section>

              <section className="surface">
                <h3 className="card-title">Workflow-Embedded Curriculum ({result.duration_weeks} Weeks)</h3>
                <p className="card-desc">
                  Every week ships a tangible workplace artifact aligned with live AI Landscape Radar signals.
                </p>
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th style={{ width: '74px' }}>Week</th>
                        <th>Module &amp; Practical Focus</th>
                        <th>Workplace Artifact</th>
                        <th>Radar Signal</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(result.curriculum_weeks || []).map((wk) => (
                        <tr key={wk.week}>
                          <td className="mono" style={{ fontWeight: 700 }}>W{wk.week}</td>
                          <td>
                            <div style={{ fontWeight: 600, marginBottom: '2px' }}>{wk.title}</div>
                            <div className="secondary" style={{ fontSize: '12.5px' }}>
                              {wk.description}
                            </div>
                          </td>
                          <td>
                            <span
                              className="tag tag-teal"
                              style={{ whiteSpace: 'normal', borderRadius: '8px', lineHeight: 1.3 }}
                            >
                              {wk.hands_on_artifact}
                            </span>
                          </td>
                          <td className="secondary" style={{ fontSize: '12.5px' }}>
                            {wk.landscape_signal}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>

              <div className="grid-2">
                <section className="surface">
                  <h3 className="card-title">Bundled Reusable Assets</h3>
                  <div className="stack-sm" style={{ marginTop: '10px' }}>
                    {(result.bundled_assets || []).map((asset) => (
                      <div key={asset.asset_id} className="surface-subtle">
                        <div className="row-between">
                          <strong style={{ fontSize: '13px' }}>{asset.title}</strong>
                          <span className="tag tag-navy">{asset.asset_type}</span>
                        </div>
                        <div className="secondary" style={{ fontSize: '12.5px', marginTop: '4px' }}>
                          {asset.role} · {asset.difficulty}
                        </div>
                      </div>
                    ))}
                  </div>
                </section>

                <section className="surface">
                  <h3 className="card-title">Gold-Layer RAG Citations</h3>
                  <div className="stack-sm" style={{ marginTop: '10px' }}>
                    {(result.gold_citations || []).map((cit) => (
                      <div key={cit.chunk_id} className="surface-subtle">
                        <div className="row-between">
                          <span className="row-wrap" style={{ gap: '6px' }}>
                            <CheckCircle2 size={14} color="#0f5c4d" />
                            <strong style={{ fontSize: '12.5px' }}>{cit.title}</strong>
                          </span>
                          <span className="mono muted" style={{ fontSize: '11px' }}>
                            score {cit.score}
                          </span>
                        </div>
                        <div className="muted mono" style={{ fontSize: '11px', marginTop: '3px' }}>
                          {cit.chunk_id} · {cit.source_type}
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
