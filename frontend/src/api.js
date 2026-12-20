const API_BASE = '/api';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) message = err.detail;
    } catch {
      // keep default message
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  health: () => request('/health'),
  overview: () => request('/overview'),
  roles: () => request('/roles'),
  radar: () => request('/radar'),
  listPrograms: () => request('/programs'),
  generateProgram: (payload) =>
    request('/programs/generate', { method: 'POST', body: JSON.stringify(payload) }),
  listAssets: (params = {}) => {
    const qs = new URLSearchParams();
    if (params.asset_type && params.asset_type !== 'All') qs.set('asset_type', params.asset_type);
    if (params.role && params.role !== 'All') qs.set('role', params.role);
    if (params.q) qs.set('q', params.q);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request(`/assets${suffix}`);
  },
  createAsset: (payload) =>
    request('/assets', { method: 'POST', body: JSON.stringify(payload) }),
  useAsset: (assetId) =>
    request(`/assets/${assetId}/use`, { method: 'POST' }),
  listProposals: () => request('/proposals'),
  generateProposal: (payload) =>
    request('/proposals/generate', { method: 'POST', body: JSON.stringify(payload) }),
  listQuests: () => request('/quests'),
  submitQuest: (payload) =>
    request('/quests/submit', { method: 'POST', body: JSON.stringify(payload) }),
  leaderboard: () => request('/leaderboard'),
  pipelineStatus: () => request('/pipeline/status'),
  runPipeline: () => request('/pipeline/run', { method: 'POST' }),
  ragSearch: (payload) =>
    request('/rag/search', { method: 'POST', body: JSON.stringify(payload) }),
  modelLatest: () => request('/model/latest'),
  modelTrain: (payload) =>
    request('/model/train', { method: 'POST', body: JSON.stringify(payload) }),
  modelScore: (payload) =>
    request('/model/score', { method: 'POST', body: JSON.stringify(payload) }),
  modelHistory: () => request('/model/history'),
};
