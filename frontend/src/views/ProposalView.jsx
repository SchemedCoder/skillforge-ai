import React, { useEffect, useMemo, useState } from 'react';
import { Copy, Download, Printer, FileText, Check } from 'lucide-react';
import { api } from '../api';

export default function ProposalView({ seedProgram }) {
  const [form, setForm] = useState({
    program_id: seedProgram?.program_id || null,
    client_name: seedProgram?.client_name || 'Horizon BFSI Global Center',
    industry: seedProgram?.industry || 'BFSI',
    executive_sponsor: 'VP of Learning & Digital Transformation',
    team_size: seedProgram?.team_size || 160,
    target_roles: seedProgram?.role_tracks?.map((r) => r.role_name) || [
      'Finance Analyst',
      'Software Engineer',
      'Product Manager',
    ],
    hours_saved_per_week: seedProgram?.roi_projection?.hours_saved_per_week || 4.0,
    adoption_rate_pct: 72,
    avg_hourly_cost_usd: seedProgram?.roi_projection?.avg_hourly_cost_usd || 70,
    program_cost_per_learner_usd: 420,
  });
  const [proposal, setProposal] = useState(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (seedProgram) {
      setForm((prev) => ({
        ...prev,
        program_id: seedProgram.program_id,
        client_name: seedProgram.client_name,
        industry: seedProgram.industry,
        team_size: seedProgram.team_size,
        target_roles: seedProgram.role_tracks?.map((r) => r.role_name) || prev.target_roles,
        hours_saved_per_week:
          seedProgram.roi_projection?.hours_saved_per_week || prev.hours_saved_per_week,
        avg_hourly_cost_usd:
          seedProgram.roi_projection?.avg_hourly_cost_usd || prev.avg_hourly_cost_usd,
      }));
    }
  }, [seedProgram]);

  useEffect(() => {
    api
      .listProposals()
      .then((rows) => {
        if (rows.length > 0 && !proposal) {
          setProposal(rows[0]);
        }
      })
      .catch(() => {});
  }, []);

  const liveRoi = useMemo(() => {
    const active = form.team_size * (form.adoption_rate_pct / 100);
    const annualHours = active * form.hours_saved_per_week * 48;
    const annualValue = annualHours * form.avg_hourly_cost_usd;
    const investment = form.team_size * form.program_cost_per_learner_usd;
    const net = annualValue - investment;
    const roiPct = (net / Math.max(1, investment)) * 100;
    const paybackWks = investment / Math.max(1, annualValue / 48);
    return {
      active: Math.round(active),
      annualHours: Math.round(annualHours),
      annualValue: Math.round(annualValue),
      investment: Math.round(investment),
      net: Math.round(net),
      roiPct: Math.round(roiPct * 10) / 10,
      paybackWks: Math.round(paybackWks * 10) / 10,
    };
  }, [form]);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const created = await api.generateProposal({
        program_id: form.program_id,
        client_name: form.client_name,
        industry: form.industry,
        executive_sponsor: form.executive_sponsor,
        team_size: Number(form.team_size),
        target_roles: form.target_roles,
        hours_saved_per_week: Number(form.hours_saved_per_week),
        adoption_rate_pct: Number(form.adoption_rate_pct),
        avg_hourly_cost_usd: Number(form.avg_hourly_cost_usd),
        program_cost_per_learner_usd: Number(form.program_cost_per_learner_usd),
      });
      setProposal(created);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = async () => {
    if (!proposal) return;
    await navigator.clipboard.writeText(proposal.markdown_content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleDownload = () => {
    if (!proposal) return;
    const blob = new Blob([proposal.markdown_content], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${proposal.client_name.toLowerCase().replace(/[^a-z0-9]+/g, '-')}-proposal.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="stack-lg">
      <div className="page-header no-print">
        <div>
          <h1 className="page-title">Pre-Sales Proposal &amp; ROI Simulator</h1>
          <p className="page-subtitle">
            Model conservative adoption and capacity-reclaim assumptions live with CFO/CHRO buyers,
            then generate a structured executive brief ready to export or print to PDF.
          </p>
        </div>
        {proposal && (
          <div className="row-wrap">
            <button className="btn btn-secondary" onClick={handleCopy}>
              {copied ? <Check size={15} /> : <Copy size={15} />}
              {copied ? 'Copied MD' : 'Copy Markdown'}
            </button>
            <button className="btn btn-secondary" onClick={handleDownload}>
              <Download size={15} /> Download .md
            </button>
            <button className="btn btn-primary" onClick={() => window.print()}>
              <Printer size={15} /> Print / PDF
            </button>
          </div>
        )}
      </div>

      <div className="split-layout">
        <form className="surface stack-md no-print" onSubmit={handleGenerate}>
          <h2 className="card-title">ROI Assumptions</h2>
          <div className="field">
            <label>Client Name</label>
            <input
              className="input"
              value={form.client_name}
              onChange={(e) => setForm({ ...form, client_name: e.target.value })}
              required
            />
          </div>
          <div className="field">
            <label>Executive Sponsor Title</label>
            <input
              className="input"
              value={form.executive_sponsor}
              onChange={(e) => setForm({ ...form, executive_sponsor: e.target.value })}
            />
          </div>
          <div className="grid-2" style={{ gap: '12px' }}>
            <div className="field">
              <label>Industry</label>
              <input
                className="input"
                value={form.industry}
                onChange={(e) => setForm({ ...form, industry: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Learners</label>
              <input
                type="number"
                className="input"
                min="5"
                max="100000"
                value={form.team_size}
                onChange={(e) => setForm({ ...form, team_size: Number(e.target.value) })}
              />
            </div>
          </div>

          <div className="range-row">
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span style={{ fontWeight: 600 }}>Hours Saved / Week</span>
              <span className="mono">{form.hours_saved_per_week} hrs</span>
            </div>
            <input
              type="range"
              min="1"
              max="12"
              step="0.5"
              value={form.hours_saved_per_week}
              onChange={(e) => setForm({ ...form, hours_saved_per_week: Number(e.target.value) })}
            />
          </div>

          <div className="range-row">
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span style={{ fontWeight: 600 }}>Weekly Active Adoption</span>
              <span className="mono">{form.adoption_rate_pct}%</span>
            </div>
            <input
              type="range"
              min="20"
              max="95"
              step="1"
              value={form.adoption_rate_pct}
              onChange={(e) => setForm({ ...form, adoption_rate_pct: Number(e.target.value) })}
            />
          </div>

          <div className="range-row">
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span style={{ fontWeight: 600 }}>Avg Loaded Hourly Cost</span>
              <span className="mono">${form.avg_hourly_cost_usd}/hr</span>
            </div>
            <input
              type="range"
              min="20"
              max="200"
              step="5"
              value={form.avg_hourly_cost_usd}
              onChange={(e) => setForm({ ...form, avg_hourly_cost_usd: Number(e.target.value) })}
            />
          </div>

          <div className="range-row">
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span style={{ fontWeight: 600 }}>Program Cost / Learner</span>
              <span className="mono">${form.program_cost_per_learner_usd}</span>
            </div>
            <input
              type="range"
              min="150"
              max="1500"
              step="20"
              value={form.program_cost_per_learner_usd}
              onChange={(e) =>
                setForm({ ...form, program_cost_per_learner_usd: Number(e.target.value) })
              }
            />
          </div>

          <div className="surface-subtle stack-sm">
            <div className="row-between">
              <span className="kpi-label">Live Modeled ROI</span>
              <strong style={{ color: 'var(--accent-primary)', fontSize: '18px' }}>
                {liveRoi.roiPct}%
              </strong>
            </div>
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span className="secondary">Annual Value</span>
              <span className="mono">${liveRoi.annualValue.toLocaleString()}</span>
            </div>
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span className="secondary">Investment</span>
              <span className="mono">${liveRoi.investment.toLocaleString()}</span>
            </div>
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span className="secondary">Payback Period</span>
              <span className="mono">{liveRoi.paybackWks} weeks</span>
            </div>
          </div>

          {error && <div className="alert alert-error">{error}</div>}

          <button
            id="btn-generate-proposal"
            type="submit"
            className="btn btn-primary"
            disabled={loading}
          >
            <FileText size={15} />
            {loading ? 'Generating Brief…' : 'Generate Executive Proposal'}
          </button>
        </form>

        <div className="stack-md">
          <div className="grid-3 no-print">
            <div className="kpi-card">
              <div className="kpi-label">Active Learners</div>
              <div className="kpi-value">{liveRoi.active}</div>
              <div className="kpi-hint">{form.adoption_rate_pct}% weekly active target</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Net Year-1 Benefit</div>
              <div className="kpi-value">${Math.round(liveRoi.net / 1000)}k</div>
              <div className="kpi-hint">{liveRoi.annualHours.toLocaleString()} hrs/yr reclaimed</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Payback Window</div>
              <div className="kpi-value">{liveRoi.paybackWks}w</div>
              <div className="kpi-hint">48-week conservative model</div>
            </div>
          </div>

          {!proposal ? (
            <div className="surface" style={{ padding: '48px 32px', textAlign: 'center' }}>
              <h2 className="card-title">No proposal generated yet</h2>
              <p className="secondary" style={{ marginTop: '6px' }}>
                Adjust the assumptions on the left and click Generate Executive Proposal to build a
                client-ready Markdown/PDF brief.
              </p>
            </div>
          ) : (
            <article className="proposal-paper">
              <div className="row-between no-print" style={{ marginBottom: '16px', paddingBottom: '12px', borderBottom: '1px solid var(--border-light)' }}>
                <span className="tag tag-teal mono">{proposal.proposal_id}</span>
                <span className="muted" style={{ fontSize: '12px' }}>
                  Created {proposal.created_at}
                </span>
              </div>
              <pre>{proposal.markdown_content}</pre>
            </article>
          )}
        </div>
      </div>
    </div>
  );
}
