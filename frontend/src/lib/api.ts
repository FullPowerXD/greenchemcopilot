const API_BASE = '/api'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.text()
    throw new Error(err || `HTTP ${res.status}`)
  }
  return res.json()
}

export const api = {
  // Analyses
  uploadAnalysis: async (formData: FormData) => {
    const res = await fetch(`${API_BASE}/analyses/upload`, { method: 'POST', body: formData })
    if (!res.ok) {
      const err = await res.text()
      throw new Error(err || `HTTP ${res.status}`)
    }
    return res.json()
  },

  listAnalyses: () =>
    request<any[]>('/analyses/'),

  getAnalysis: (id: number) =>
    request<any>(`/analyses/${id}`),

  validateAnalysis: (id: number, decision: string, notes?: string) =>
    request<any>(`/analyses/${id}/validate`, {
      method: 'PUT',
      body: JSON.stringify({ decision, notes }),
    }),

  generateReport: (id: number) =>
    request<{ report_path: string; download_url: string }>(`/analyses/${id}/generate-report`, { method: 'POST' }),

  // Knowledge
  uploadKnowledge: (formData: FormData) =>
    fetch(`${API_BASE}/knowledge/upload`, { method: 'POST', body: formData }).then(r => r.json()),

  listKnowledge: () =>
    request<any[]>('/knowledge/'),

  deleteKnowledge: (id: number) =>
    request<any>(`/knowledge/${id}`, { method: 'DELETE' }),

  getKnowledgeStats: () =>
    request<any>('/knowledge/stats'),

  getKnowledgeChunks: (docId: number) =>
    request<any[]>(`/knowledge/${docId}/chunks`),

  // Validation Feedback
  submitFeedback: (body: any) =>
    request<any>('/validation/submit', { method: 'POST', body: JSON.stringify(body) }),

  getValidationHistory: () =>
    request<any[]>('/validation/history'),

  // Analytics
  getFeedbackAnalytics: () =>
    request<any>('/analytics/feedback'),

  getHistoricalAnalytics: () =>
    request<any>('/analytics/historical'),

  getScoringWeights: () =>
    request<any>('/analytics/weights'),

  getChemicalSummary: () =>
    request<any>('/analytics/chemical-summary'),

  // Health
  health: () => request<{ status: string }>('/api/health'),
}
