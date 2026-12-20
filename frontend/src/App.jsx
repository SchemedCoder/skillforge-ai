import React, { useEffect, useState } from 'react';
import {
  Compass,
  Workflow,
  Library,
  FileSpreadsheet,
  Trophy,
  Database,
  BrainCircuit,
  Menu,
  X,
} from 'lucide-react';
import { api } from './api';
import OverviewView from './views/OverviewView';
import StudioView from './views/StudioView';
import AssetsView from './views/AssetsView';
import ProposalView from './views/ProposalView';
import ArcadeView from './views/ArcadeView';
import PipelineView from './views/PipelineView';
import ModelLabView from './views/ModelLabView';

const NAV_ITEMS = [
  { id: 'overview', label: 'Executive Overview', icon: Compass, group: 'Workspace' },
  { id: 'studio', label: 'Solution Studio', icon: Workflow, group: 'Workspace' },
  { id: 'assets', label: 'Reusable Assets', icon: Library, group: 'Workspace' },
  { id: 'proposal', label: 'Proposal & ROI', icon: FileSpreadsheet, group: 'Pre-Sales' },
  { id: 'arcade', label: 'Gamified Lab', icon: Trophy, group: 'Pre-Sales' },
  { id: 'pipeline', label: 'Data & RAG Pipeline', icon: Database, group: 'Engineering' },
  { id: 'model', label: 'BFSI Model Lab', icon: BrainCircuit, group: 'Engineering' },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [health, setHealth] = useState(null);
  const [sharedProgram, setSharedProgram] = useState(null);

  useEffect(() => {
    api.health().then(setHealth).catch(() => {});
  }, []);

  const currentItem = NAV_ITEMS.find((n) => n.id === activeTab) || NAV_ITEMS[0];
  const isLiveLLM = health?.provider?.is_live_cloud_llm;

  const navigate = (tabId) => {
    setActiveTab(tabId);
    setSidebarOpen(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSendToProposal = (program) => {
    setSharedProgram(program);
    navigate('proposal');
  };

  const groups = ['Workspace', 'Pre-Sales', 'Engineering'];

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="brand">
          <div className="brand-mark">S</div>
          <div>
            <div className="brand-title">SkillForge AI</div>
            <div className="brand-sub">Enterprise Learning Studio</div>
          </div>
        </div>

        {groups.map((group) => (
          <div key={group} style={{ marginBottom: '12px' }}>
            <div className="nav-section-label">{group}</div>
            <nav className="nav-list">
              {NAV_ITEMS.filter((item) => item.group === group).map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.id}
                    id={`nav-${item.id}`}
                    className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
                    onClick={() => navigate(item.id)}
                  >
                    <Icon size={17} />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </nav>
          </div>
        ))}

        <div className="sidebar-footer">
          <div style={{ fontWeight: 600, color: '#dce2e8', fontSize: '11.5px' }}>
            Inference Provider
          </div>
          <div className="provider-pill">
            <span className={`status-dot ${isLiveLLM ? '' : 'demo'}`} />
            <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {health?.provider?.active_label || 'loading…'}
            </span>
          </div>
          <div style={{ marginTop: '10px', fontSize: '11px', lineHeight: 1.45 }}>
            Azure OpenAI · AWS Bedrock · OpenAI ready via <span className="mono">.env</span>
          </div>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="row-wrap">
            <button
              className="mobile-menu-btn"
              onClick={() => setSidebarOpen((v) => !v)}
              aria-label="Toggle navigation"
            >
              {sidebarOpen ? <X size={18} /> : <Menu size={18} />}
            </button>
            <span className="topbar-title">{currentItem.label}</span>
          </div>
          <div className="topbar-meta">
            <span className="tag tag-teal">Medallion RAG</span>
            <span className="mono" style={{ fontSize: '12px' }}>
              v{health?.version || '1.0.0'}
            </span>
          </div>
        </header>

        <main className="content-wrap">
          {activeTab === 'overview' && <OverviewView onNavigate={navigate} />}
          {activeTab === 'studio' && (
            <StudioView onSendToProposal={handleSendToProposal} />
          )}
          {activeTab === 'assets' && <AssetsView />}
          {activeTab === 'proposal' && (
            <ProposalView seedProgram={sharedProgram} />
          )}
          {activeTab === 'arcade' && <ArcadeView />}
          {activeTab === 'pipeline' && <PipelineView />}
          {activeTab === 'model' && <ModelLabView />}
        </main>
      </div>
    </div>
  );
}
