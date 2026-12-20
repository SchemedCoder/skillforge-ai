import React, { useEffect, useState } from 'react';
import { Copy, Download, Plus, Search, X, Check } from 'lucide-react';
import { api } from '../api';

const ASSET_TYPES = ['All', 'Prompt Pack', 'Agent SOP', 'Workflow Blueprint', 'Evaluation Rubric', 'Case Study'];
const ROLE_FILTERS = [
  'All',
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

export default function AssetsView() {
  const [assets, setAssets] = useState([]);
  const [assetType, setAssetType] = useState('All');
  const [roleFilter, setRoleFilter] = useState('All');
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState(null);
  const [copiedId, setCopiedId] = useState(null);
  const [showCreate, setShowCreate] = useState(false);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState('');
  const [newAsset, setNewAsset] = useState({
    title: '',
    asset_type: 'Prompt Pack',
    role: 'Product Manager',
    industry: 'Cross-Industry',
    difficulty: 'Intermediate',
    summary: '',
    tags: 'Governance, HITL',
    content: '',
  });

  const loadAssets = () => {
    api
      .listAssets({ asset_type: assetType, role: roleFilter, q: query })
      .then(setAssets)
      .catch((err) => setError(err.message));
  };

  useEffect(() => {
    loadAssets();
  }, [assetType, roleFilter]);

  const handleSearch = (e) => {
    e.preventDefault();
    loadAssets();
  };

  const handleCopy = async (asset) => {
    await navigator.clipboard.writeText(asset.content);
    setCopiedId(asset.asset_id);
    setTimeout(() => setCopiedId(null), 1800);
    const updated = await api.useAsset(asset.asset_id).catch(() => null);
    if (updated) {
      setAssets((prev) =>
        prev.map((a) =>
          a.asset_id === asset.asset_id ? { ...a, usage_count: updated.usage_count } : a
        )
      );
      setSelected((prev) =>
        prev && prev.asset_id === asset.asset_id
          ? { ...prev, usage_count: updated.usage_count }
          : prev
      );
    }
  };

  const handleDownload = async (asset) => {
    const ext = asset.asset_type === 'Workflow Blueprint' ? 'json' : 'md';
    const blob = new Blob([asset.content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${asset.asset_id}.${ext}`;
    a.click();
    URL.revokeObjectURL(url);
    await api.useAsset(asset.asset_id).catch(() => null);
    loadAssets();
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setCreating(true);
    setError('');
    try {
      const payload = {
        ...newAsset,
        tags: newAsset.tags.split(',').map((t) => t.trim()).filter(Boolean),
      };
      const created = await api.createAsset(payload);
      setShowCreate(false);
      setNewAsset({
        title: '',
        asset_type: 'Prompt Pack',
        role: 'Product Manager',
        industry: 'Cross-Industry',
        difficulty: 'Intermediate',
        summary: '',
        tags: 'Governance, HITL',
        content: '',
      });
      loadAssets();
      setSelected(created);
    } catch (err) {
      setError(err.message);
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="stack-lg">
      <div className="page-header">
        <div>
          <h1 className="page-title">Reusable Enterprise Learning Assets</h1>
          <p className="page-subtitle">
            Production-ready prompt packs, Agent SOPs, JSON workflow blueprints, and evaluation
            rubrics. Creating a new asset automatically indexes it into the Gold-layer RAG corpus.
          </p>
        </div>
        <button
          id="btn-new-asset"
          className="btn btn-primary"
          onClick={() => setShowCreate(true)}
        >
          <Plus size={15} /> Create &amp; Index Asset
        </button>
      </div>

      <section className="surface">
        <form onSubmit={handleSearch} className="row-wrap" style={{ justifyContent: 'space-between' }}>
          <div className="row-wrap" style={{ flex: 1, minWidth: '240px' }}>
            <div style={{ position: 'relative', flex: 1, minWidth: '200px' }}>
              <Search
                size={15}
                color="#76808a"
                style={{ position: 'absolute', left: '11px', top: '12px' }}
              />
              <input
                className="input"
                style={{ paddingLeft: '34px' }}
                placeholder="Search prompts, SOPs, workflows, tags…"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
            </div>
            <select
              className="select"
              style={{ width: 'auto', minWidth: '170px' }}
              value={assetType}
              onChange={(e) => setAssetType(e.target.value)}
            >
              {ASSET_TYPES.map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
            <select
              className="select"
              style={{ width: 'auto', minWidth: '185px' }}
              value={roleFilter}
              onChange={(e) => setRoleFilter(e.target.value)}
            >
              {ROLE_FILTERS.map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
            <button type="submit" className="btn btn-secondary">
              Filter
            </button>
          </div>
          <span className="muted mono" style={{ fontSize: '12px' }}>
            {assets.length} asset(s)
          </span>
        </form>
      </section>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-3">
        {assets.map((asset) => (
          <article
            key={asset.asset_id}
            className="asset-card"
            onClick={() => setSelected(asset)}
          >
            <div className="row-between">
              <span
                className={`tag ${
                  asset.asset_type === 'Workflow Blueprint'
                    ? 'tag-teal'
                    : asset.asset_type === 'Agent SOP'
                    ? 'tag-warm'
                    : asset.asset_type === 'Case Study'
                    ? 'tag-gold'
                    : 'tag-navy'
                }`}
              >
                {asset.asset_type}
              </span>
              <span className="muted mono" style={{ fontSize: '11px' }}>
                {asset.usage_count} uses
              </span>
            </div>
            <h3 className="card-title" style={{ marginBottom: 0 }}>{asset.title}</h3>
            <p className="secondary" style={{ fontSize: '13px', flex: 1 }}>
              {asset.summary}
            </p>
            <div className="row-between" style={{ paddingTop: '6px', borderTop: '1px solid var(--border-light)' }}>
              <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--ink-secondary)' }}>
                {asset.role}
              </span>
              <span className="muted" style={{ fontSize: '12px' }}>{asset.difficulty}</span>
            </div>
          </article>
        ))}
      </div>

      {selected && (
        <div className="modal-backdrop" onClick={() => setSelected(null)}>
          <div className="modal-panel stack-md" onClick={(e) => e.stopPropagation()}>
            <div className="row-between">
              <div className="row-wrap">
                <span className="tag tag-navy">{selected.asset_type}</span>
                <span className="tag tag-teal">{selected.role}</span>
                <span className="tag">{selected.difficulty}</span>
              </div>
              <button className="btn btn-ghost btn-sm" onClick={() => setSelected(null)}>
                <X size={18} />
              </button>
            </div>
            <div>
              <h2 className="page-title" style={{ fontSize: '24px' }}>{selected.title}</h2>
              <p className="secondary" style={{ marginTop: '6px' }}>{selected.summary}</p>
            </div>
            <div className="row-wrap">
              {(selected.tags || []).map((tag) => (
                <span key={tag} className="tag">#{tag}</span>
              ))}
            </div>
            <div className="code-block">{selected.content}</div>
            <div className="row-between">
              <span className="muted mono" style={{ fontSize: '12px' }}>
                {selected.asset_id} · {selected.usage_count} team reuses
              </span>
              <div className="row-wrap">
                <button className="btn btn-secondary" onClick={() => handleDownload(selected)}>
                  <Download size={15} /> Download
                </button>
                <button className="btn btn-primary" onClick={() => handleCopy(selected)}>
                  {copiedId === selected.asset_id ? <Check size={15} /> : <Copy size={15} />}
                  {copiedId === selected.asset_id ? 'Copied!' : 'Copy Asset'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {showCreate && (
        <div className="modal-backdrop" onClick={() => setShowCreate(false)}>
          <form className="modal-panel stack-md" onClick={(e) => e.stopPropagation()} onSubmit={handleCreate}>
            <div className="row-between">
              <h2 className="card-title" style={{ fontSize: '20px' }}>
                Publish &amp; Index Reusable Asset
              </h2>
              <button type="button" className="btn btn-ghost btn-sm" onClick={() => setShowCreate(false)}>
                <X size={18} />
              </button>
            </div>
            <p className="secondary" style={{ fontSize: '13px', marginTop: '-8px' }}>
              Saved to SQLite and immediately pushed to the Gold RAG corpus for future agent runs.
            </p>
            <div className="field">
              <label>Asset Title</label>
              <input
                className="input"
                required
                placeholder="e.g., Vendor Contract Redline Agent Prompt"
                value={newAsset.title}
                onChange={(e) => setNewAsset({ ...newAsset, title: e.target.value })}
              />
            </div>
            <div className="grid-3" style={{ gap: '12px' }}>
              <div className="field">
                <label>Type</label>
                <select
                  className="select"
                  value={newAsset.asset_type}
                  onChange={(e) => setNewAsset({ ...newAsset, asset_type: e.target.value })}
                >
                  {ASSET_TYPES.filter((t) => t !== 'All').map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Target Role</label>
                <select
                  className="select"
                  value={newAsset.role}
                  onChange={(e) => setNewAsset({ ...newAsset, role: e.target.value })}
                >
                  {ROLE_FILTERS.filter((r) => r !== 'All').map((r) => (
                    <option key={r}>{r}</option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Difficulty</label>
                <select
                  className="select"
                  value={newAsset.difficulty}
                  onChange={(e) => setNewAsset({ ...newAsset, difficulty: e.target.value })}
                >
                  <option>Beginner</option>
                  <option>Intermediate</option>
                  <option>Advanced</option>
                </select>
              </div>
            </div>
            <div className="field">
              <label>One-Line Summary</label>
              <input
                className="input"
                required
                value={newAsset.summary}
                onChange={(e) => setNewAsset({ ...newAsset, summary: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Tags (comma-separated)</label>
              <input
                className="input"
                value={newAsset.tags}
                onChange={(e) => setNewAsset({ ...newAsset, tags: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Reusable Content (Markdown Prompt, SOP, or JSON Blueprint)</label>
              <textarea
                className="textarea mono"
                style={{ minHeight: '150px', fontSize: '12.5px' }}
                required
                value={newAsset.content}
                onChange={(e) => setNewAsset({ ...newAsset, content: e.target.value })}
              />
            </div>
            <div className="row-between">
              <span />
              <div className="row-wrap">
                <button type="button" className="btn btn-secondary" onClick={() => setShowCreate(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={creating}>
                  {creating ? 'Indexing…' : 'Save & Index in Gold RAG'}
                </button>
              </div>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
