import axios from 'axios'

// In development, use proxy (/api), in production use full URL
const API_BASE_URL = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? '/api' : 'http://localhost:8000/api')

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    // Ensure we're setting the Authorization header correctly
    config.headers.Authorization = `Bearer ${token.trim()}`
  }
  return config
}, (error) => {
  return Promise.reject(error)
})

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      window.location.href = '/auth/login'
    }
    return Promise.reject(error)
  }
)

export default api

// Auth API
export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  signup: (data: { email: string; password: string; full_name: string; client_id: number }) =>
    api.post('/auth/signup', data),
  getMe: () => api.get('/auth/me'),
}

// Platforms API
export const platformsAPI = {
  getAll: () => api.get('/platforms'),
  getById: (id: number) => api.get(`/platforms/${id}`),
}

// Integrations API
export const integrationsAPI = {
  getAll: () => api.get('/integrations'),
  create: (data: any) => api.post('/integrations', data),
  getById: (id: number) => api.get(`/integrations/${id}`),
  update: (id: number, data: any) => api.put(`/integrations/${id}`, data),
  delete: (id: number) => api.delete(`/integrations/${id}`),
  getAccounts: (id: number) => api.get(`/integrations/${id}/accounts`),
  getFields: (id: number, sourceId?: string) =>
    api.get(`/integrations/${id}/fields`, { params: { source_id: sourceId } }),
}

// Field Mappings API
export const fieldMappingsAPI = {
  getAll: (params?: { platform_id?: number; integration_id?: number }) =>
    api.get('/field-mappings', { params }),
  create: (data: any) => api.post('/field-mappings', data),
  getById: (id: number) => api.get(`/field-mappings/${id}`),
  update: (id: number, data: any) => api.put(`/field-mappings/${id}`, data),
}

// Leads API
export const leadsAPI = {
  getAll: (params?: {
    platform_id?: number;
    start_date?: string;
    end_date?: string;
    limit?: number;
    offset?: number;
  }) => api.get('/leads', { params }),
  getById: (id: number) => api.get(`/leads/${id}`),
  getStats: (days?: number) => api.get('/leads/stats', { params: { days } }),
  create: (data: any) => api.post('/leads', data),
}

