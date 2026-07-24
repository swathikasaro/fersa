import axios from 'axios'

const API_BASE = 'http://localhost:8000/api'

const getHeaders = () => ({
  Authorization: `Bearer ${localStorage.getItem('fersa_token') || ''}`
})

// Add a response interceptor to handle 401s globally
axios.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('fersa_token');
      window.location.reload(); // Force redirect to login
    }
    return Promise.reject(error);
  }
);

export const chatApi = {
  sendMessage: async (message: string, sessionId: string | null = null, userId: string = 'default_user') => {
    const response = await axios.post(`${API_BASE}/chat`, {
      message,
      session_id: sessionId,
      user_id: userId
    }, { headers: getHeaders() })
    return response.data
  },

  confirmAction: async (token: string, payload: any, sessionId: string | null, userId: string = 'default_user') => {
    const response = await axios.post(`${API_BASE}/chat/confirm`, {
      token,
      payload,
      session_id: sessionId,
      user_id: userId
    }, { headers: getHeaders() })
    return response.data
  },

  getAuditLogs: async (userId?: string, sessionId?: string) => {
    const response = await axios.get(`${API_BASE}/audit`, {
      params: { user_id: userId, session_id: sessionId },
      headers: getHeaders()
    })
    return response.data
  },

  getDashboardMetrics: async (startDate: string, endDate: string) => {
    const response = await axios.get(`${API_BASE}/dashboard/metrics`, {
      params: { start_date: startDate, end_date: endDate },
      headers: getHeaders()
    })
    return response.data
  }
}
