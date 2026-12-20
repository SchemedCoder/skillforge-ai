import React, { useEffect, useState } from 'react';
import { RefreshCw, Search, Database, ArrowRight } from 'lucide-react';
import { api } from '../api';

export default function PipelineView() {
  const [status, setStatus] = useState(null);
  const [radar, setRadar] = useState([]);
  const [running, setRunning] = useState(false);
  const [ragQuery, setRagQuery] = useState('finance variance citation HITL');
  const [ragFilter, setRagFilter] = useState('all');
  const [ragResults, setRagResults] = useState([]);
  const [error, setError] = useState('');
  const [banner, setBanner] = useState('');

  const loadAll = () => {
    Promise.all([api.pipelineStatus(), api.radar()])
      .then(([st, rd]) => {
        setStatus(st);
        setRadar(rd);
      })
      .catch((err) => setError(err.message));
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleRunPipeline = async () => {
    setRunning(true);
    setError('');
    setBanner('');
    try {
      const res = await api.runPipeline();
      setBanner(
        `Medallion pipeline ${res.run_id} succeeded in ${res.duration_ms}ms — Bronze ${res.bronze_records} → Silver ${res.silver_records} (DQ ${res.quality_score_pct}%).`
      );
      loadAll();
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  const handleRagSearch = async (e) => {
    if (e) e.preventDefault();
    try {
      const res = await api.ragSearch({
        query: ragQuery,
        top_k: 5,
        source_filter: ragFilter,
      });
      setRagResults(res.results);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    handleRagSearch();
  }, []);

  const latest = status?.latest_run;

  return (
    <div className="stack-lg">
      <div className="page-header">
        <div>
          <h1 className="page-title">Medallion Data &amp; RAG Pipeline</h1>
          <p className="page-subtitle">
            Raw snapshots flow through Bronze → Silver → Gold with deduplication, schema checks,
            BM25 retrieval indexing, and live AI Landscape Radar signals feeding the product roadmap.
          </p>
        </div>
        <button
          id="btn-rerun-pipeline"
          className="btn btn-primary"
          onClick={handleRunPipeline}
          disabled={running}
        >
          <RefreshCw size={15} /> {running ? 'Running Pipeline…' : 'Re-Run Medallion Pipeline'}
        </button>
      </div>

      {banner && <div className="alert alert-success">{banner}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      {latest && (
        <div className="lineage-grid">
          {latest.lineage_steps.map((step) => {
            const cls = step.layer.toLowerCase();
            return (
              <div key={step.layer} className={`lineage-stage ${cls} stack-sm`}>
                <div className="row-between">
                  <strong style={{ fontSize: '15px' }}>{step.layer} Layer</strong>
                  <span className="tag tag-teal mono">OK</span>
                </div>
                <div className="mono muted" style={{ fontSize: '11.5px' }}>
                  {step.artifact}
                </div>
                <div style={{ fontSize: '20px', fontWeight: 700, fontFamily: 'var(--font-serif)' }}>
                  {step.records_in} <ArrowRight size={14} style={{ verticalAlign: 'middle' }} />{' '}
                  {step.records_out} <span style={{ fontSize: '13px', fontWeight: 400 }}>rows</span>
                </div>
                <p className="secondary" style={{ fontSize: '12.5px' }}>{step.checks}</p>
              </div>
            );
          })}
        </div>
      )}

      <div className="grid-2" style={{ alignItems: 'start' }}>
        <section className="surface stack-md">
          <div>
            <h2 className="card-title">Gold-Layer RAG Retrieval Tester (BM25)</h2>
            <p className="card-desc" style={{ marginBottom: 0 }}>
              Verify exactly which curated chunks ground the 4-agent orchestrator.
            </p>
          </div>
          <form onSubmit={handleRagSearch} className="row-wrap">
            <input
              id="rag-query-input"
              className="input"
              style={{ flex: 1, minWidth: '180px' }}
              value={ragQuery}
              onChange={(e) => setRagQuery(e.target.value)}
              placeholder="Search Gold corpus…"
            />
            <select
              className="select"
              style={{ width: 'auto' }}
              value={ragFilter}
              onChange={(e) => setRagFilter(e.target.value)}
            >
              <option value="all">All Sources</option>
              <option value="role_benchmark">Role Benchmarks</option>
              <option value="learning_asset">Learning Assets</option>
              <option value="landscape_radar">Landscape Radar</option>
            </select>
            <button type="submit" className="btn btn-secondary">
              <Search size={14} /> Query
            </button>
          </form>
          <div className="stack-sm">
            {ragResults.map((hit) => (
              <div key={hit.chunk_id} className="surface-subtle">
                <div className="row-between" style={{ flexWrap: 'nowrap', alignItems: 'flex-start' }}>
                  <strong style={{ fontSize: '13px', lineHeight: 1.35 }}>{hit.title}</strong>
                  <span className="tag tag-teal mono">score {hit.score}</span>
                </div>
                <div className="muted mono" style={{ fontSize: '11px', margin: '3px 0 5px' }}>
                  {hit.source_type} · {hit.role_tag}
                </div>
                <p className="secondary" style={{ fontSize: '12.5px' }}>
                  {hit.body}
                </p>
              </div>
            ))}
          </div>
        </section>

        <section className="surface stack-md">
          <div>
            <h2 className="card-title">Gold Serving Tables</h2>
            <p className="card-desc" style={{ marginBottom: 0 }}>
              Live SQLite row counts powering API endpoints, agents, and pre-sales ROI models.
            </p>
          </div>
          <div className="stack-sm">
            {Object.entries(status?.gold_counts || {}).map(([table, count]) => (
              <div
                key={table}
                className="row-between surface-subtle"
                style={{ padding: '11px 14px' }}
              >
                <span className="row-wrap mono" style={{ fontSize: '12.5px', fontWeight: 600 }}>
                  <Database size={14} color="#0f5c4d" /> {table}
                </span>
                <span className="tag tag-navy mono">{count} rows</span>
              </div>
            ))}
          </div>

          <hr className="divider" style={{ margin: '6px 0' }} />

          <div className="kpi-label">Pipeline Run Lineage History</div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Run ID</th>
                  <th>B → S</th>
                  <th>DQ</th>
                  <th>Latency</th>
                </tr>
              </thead>
              <tbody>
                {(status?.history || []).slice(0, 5).map((run) => (
                  <tr key={run.run_id}>
                    <td className="mono" style={{ fontSize: '12px' }}>{run.run_id}</td>
                    <td className="mono">{run.bronze_records} → {run.silver_records}</td>
                    <td>
                      <span className="tag tag-teal mono">{run.quality_score_pct}%</span>
                    </td>
                    <td className="mono muted">{run.duration_ms} ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      <section className="surface">
        <h2 className="card-title">AI Landscape Radar (Roadmap Feed)</h2>
        <p className="card-desc">
          Tracks evolving GenAI &amp; Agentic AI trends and converts them into concrete curriculum updates.
        </p>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Trend</th>
                <th>Stage</th>
                <th>Impact</th>
                <th>Curriculum Signal</th>
                <th>Target Roles</th>
              </tr>
            </thead>
            <tbody>
              {radar.map((item) => (
                <tr key={item.trend_id}>
                  <td>
                    <div style={{ fontWeight: 600 }}>{item.title}</div>
                    <div className="muted" style={{ fontSize: '12px' }}>{item.category}</div>
                  </td>
                  <td>
                    <span
                      className={`tag ${
                        item.maturity_stage === 'Adopt'
                          ? 'tag-teal'
                          : item.maturity_stage === 'Trial'
                          ? 'tag-gold'
                          : 'tag-warm'
                      }`}
                    >
                      {item.maturity_stage}
                    </span>
                  </td>
                  <td className="mono" style={{ fontWeight: 700 }}>
                    {item.enterprise_impact_score}/10
                  </td>
                  <td className="secondary" style={{ fontSize: '13px' }}>
                    {item.curriculum_signal}
                  </td>
                  <td>
                    <div className="row-wrap" style={{ gap: '4px' }}>
                      {item.mapped_roles.map((r) => (
                        <span key={r} className="tag" style={{ fontSize: '11px' }}>
                          {r}
                        </span>
                      ))}
                    </div>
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
