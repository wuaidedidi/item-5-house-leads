import http from './http'

export const authApi = {
  login: (data) => http.post('/auth/login', data),
  register: (data) => http.post('/auth/register', data),
  me: () => http.get('/auth/me'),
  updateMe: (data) => http.put('/auth/me', data),
  changePassword: (data) => http.put('/auth/password', data),
}

export const dashboardApi = {
  overview: () => http.get('/dashboard/overview'),
}

export const leadApi = {
  list: (params) => http.get('/leads', { params }),
  detail: (id) => http.get(`/leads/${id}`),
  create: (data) => http.post('/leads', data),
  update: (id, data) => http.put(`/leads/${id}`, data),
  assign: (id, data) => http.post(`/leads/${id}/assign`, data),
  remove: (id) => http.delete(`/leads/${id}`),
}

export const appointmentApi = {
  create: (data) => http.post('/appointments', data),
  complete: (id) => http.put(`/appointments/${id}/complete`),
}

export const quoteApi = {
  create: (data) => http.post('/quotes', data),
}

export const contractApi = {
  create: (data) => http.post('/contracts', data),
}

export const followupApi = {
  list: (params) => http.get('/followups', { params }),
  calendar: (params) => http.get('/followups/calendar', { params }),
  create: (data) => http.post('/followups', data),
  update: (id, data) => http.put(`/followups/${id}`, data),
  complete: (id, result) => http.put(`/followups/${id}/complete`, null, { params: { result } }),
}

export const logApi = {
  create: (data) => http.post('/logs', data),
}

export const segmentApi = {
  list: () => http.get('/segments'),
}

export const targetApi = {
  list: () => http.get('/targets'),
}

export const userApi = {
  list: (params) => http.get('/users', { params }),
  update: (id, data) => http.put(`/users/${id}`, data),
}
