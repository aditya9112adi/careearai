import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 65000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cp_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const serverMsg = err?.response?.data?.error?.message;
    const remediation = err?.response?.data?.error?.remediation;
    if (serverMsg) {
      err.friendlyMessage = serverMsg;
    } else if (!err?.response) {
      err.friendlyMessage =
        'Unable to reach the backend server. The server may be waking up or blocking this origin via CORS—please retry in a few seconds.';
    } else {
      err.friendlyMessage = err.message || 'An unexpected error occurred.';
    }
    err.remediation = remediation || null;
    if (err?.response?.status === 401 && !err.config?.url?.includes('/auth/login')) {
      localStorage.removeItem('cp_token');
      localStorage.removeItem('cp_user');
    }
    return Promise.reject(err);
  }
);

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
  updateMe: (data) => api.put('/auth/me', data),
};

export const dashboardAPI = {
  candidate: () => api.get('/dashboard/candidate'),
};

export const resumeAPI = {
  upload: (file) => {
    const fd = new FormData();
    fd.append('file', file);
    return api.post('/resumes/upload', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  list: () => api.get('/resumes'),
  get: (id) => api.get(`/resumes/${id}`),
  getEval: (id) => api.get(`/resumes/${id}/eval`),
  updateProfile: (id, structured_profile) =>
    api.put(`/resumes/${id}/profile`, { structured_profile }),
  compare: (oldId, newId) => api.get(`/resumes/compare/${oldId}/${newId}`),
  downloadReport: (id) => api.get(`/resumes/${id}/report`, { responseType: 'blob' }),
  remove: (id) => api.delete(`/resumes/${id}`),
};

export const careerAPI = {
  listRoles: (params) => api.get('/careers/roles', { params }),
  recommend: (payload) => api.post('/careers/recommend', payload),
  byResume: (resumeId, params) => api.get(`/careers/recommendations/resume/${resumeId}`, { params }),
  detail: (recId) => api.get(`/careers/recommendations/${recId}`),
  compare: (resume_id, role_ids) => api.post('/careers/compare', { resume_id, role_ids }),
  benchmark: (resumeId) => api.get(`/careers/benchmark/${resumeId}`),
};

export const learningAPI = {
  roadmap: (recId) => api.get(`/learning/roadmap/${recId}`),
  progress: () => api.get('/learning/progress'),
  toggleProgress: (payload) => api.post('/learning/progress', payload),
};

export const skillAPI = {
  list: (params) => api.get('/skills', { params }),
};

export const bookmarkAPI = {
  list: () => api.get('/bookmarks'),
  toggle: (item_type, item_id) => api.post('/bookmarks/toggle', { item_type, item_id }),
};

export const adminAPI = {
  analytics: () => api.get('/admin/analytics'),
  users: (params) => api.get('/admin/users', { params }),
  setUserStatus: (userId, is_active) =>
    api.patch(`/admin/users/${userId}/status`, null, { params: { is_active } }),
  createRole: (data) => api.post('/admin/roles', data),
  updateRole: (id, data) => api.put(`/admin/roles/${id}`, data),
  deleteRole: (id) => api.delete(`/admin/roles/${id}`),
  createSkill: (data) => api.post('/admin/skills', data),
  updateSkill: (id, data) => api.put(`/admin/skills/${id}`, data),
  deleteSkill: (id) => api.delete(`/admin/skills/${id}`),
  listResources: () => api.get('/admin/resources'),
  createResource: (data) => api.post('/admin/resources', data),
  updateResource: (id, data) => api.put(`/admin/resources/${id}`, data),
  deleteResource: (id) => api.delete(`/admin/resources/${id}`),
  indexStatus: () => api.get('/admin/index/status'),
  rebuildIndex: () => api.post('/admin/index/rebuild'),
  logs: (limit = 50) => api.get('/admin/logs', { params: { limit } }),
};

export default api;
