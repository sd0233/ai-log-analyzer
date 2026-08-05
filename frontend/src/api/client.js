const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(`${res.status} ${res.statusText}: ${text}`);
  }
  return res.json();
}

export const api = {
  health: () => request('/api/health'),
  issueTypes: () => request('/api/issue-types'),
  issueGroups: (includeIgnored = false) =>
    request(`/api/events/issues?include_ignored=${includeIgnored}`),
  query: (question) =>
    request('/api/query', { method: 'POST', body: JSON.stringify({ question }) }),
  createIncident: (payload) =>
    request('/api/incidents', { method: 'POST', body: JSON.stringify(payload) }),
  ignoreIssue: (payload) =>
    request('/api/incidents/ignore', { method: 'POST', body: JSON.stringify(payload) }),
  unignoreIssue: (payload) =>
    request('/api/incidents/unignore', { method: 'POST', body: JSON.stringify(payload) }),
};

uploadLogs: async (formData) => {
    const res = await fetch(`${BASE_URL}/api/ingest/upload`, { method: 'POST', body: formData });
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new Error(`${res.status} ${res.statusText}: ${text}`);
    }
    return res.json();
  },


  listIncidents: () => request('/api/incidents'),
  getSuggestions: (id) => request(`/api/incidents/${id}/suggestions`),
  resolveIncident: (id, resolution_text) =>
    request(`/api/incidents/${id}/resolve`, { method: 'POST', body: JSON.stringify({ resolution_text }) }),