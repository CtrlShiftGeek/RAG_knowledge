const API_URL = 'http://localhost:8000';

export const documentsApi = {
  upload: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_URL}/api/v1/documents/upload`, {
      method: 'POST',
      body: formData,
    });
    return res.json();
  },

  list: async (page = 1, pageSize = 20) => {
    const res = await fetch(`${API_URL}/api/v1/documents?page=${page}&page_size=${pageSize}`);
    return res.json();
  },

  delete: async (id: string) => {
    await fetch(`${API_URL}/api/v1/documents/${id}`, { method: 'DELETE' });
  },
};

export const chatApi = {
  send: async (message: string, conversationId?: string) => {
    const res = await fetch(`${API_URL}/api/v1/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, conversation_id: conversationId, include_sources: true }),
    });
    return res.json();
  },

  listConversations: async () => {
    const res = await fetch(`${API_URL}/api/v1/chat/conversations`);
    return res.json();
  },

  getMessages: async (conversationId: string) => {
    const res = await fetch(`${API_URL}/api/v1/chat/conversations/${conversationId}`);
    return res.json();
  },
};

export const analyticsApi = {
  getOverview: async () => {
    const res = await fetch(`${API_URL}/api/v1/analytics/overview`);
    return res.json();
  },

  getUsageTrend: async (days = 7) => {
    const res = await fetch(`${API_URL}/api/v1/analytics/usage-trend?days=${days}`);
    return res.json();
  },

  getTopicStats: async () => {
    const res = await fetch(`${API_URL}/api/v1/analytics/topic-stats`);
    return res.json();
  },

  getQueryLog: async (page = 1, pageSize = 20) => {
    const res = await fetch(`${API_URL}/api/v1/analytics/query-log?page=${page}&page_size=${pageSize}`);
    return res.json();
  },
};