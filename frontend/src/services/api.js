import axios from 'axios';
import { addRequest } from '../utils/offlineQueue';

const RAW_API_URL = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api';
const ACCESS_TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';
const LEGACY_ACCESS_TOKEN_KEYS = ['tuteur_token', 'token', 'authToken'];
const LEGACY_REFRESH_TOKEN_KEYS = ['tuteur_refresh_token'];

function normalizeApiBaseUrl(rawUrl) {
  const base = String(rawUrl || '').trim().replace(/\/$/, '');
  if (!base) return 'http://127.0.0.1:8000/api';
  const withoutDuplicateApi = base.replace(/\/api\/api$/i, '/api');
  if (withoutDuplicateApi.endsWith('/api')) return withoutDuplicateApi;
  return `${withoutDuplicateApi}/api`;
}

const API_BASE_URL = normalizeApiBaseUrl(RAW_API_URL);
const getAccess = () => {
  const primary = localStorage.getItem(ACCESS_TOKEN_KEY);
  if (primary) return primary;

  for (const key of LEGACY_ACCESS_TOKEN_KEYS) {
    const legacy = localStorage.getItem(key);
    if (legacy) {
      localStorage.setItem(ACCESS_TOKEN_KEY, legacy);
      return legacy;
    }
  }
  return null;
};

const getRefresh = () => {
  const primary = localStorage.getItem(REFRESH_TOKEN_KEY);
  if (primary) return primary;

  for (const key of LEGACY_REFRESH_TOKEN_KEYS) {
    const legacy = localStorage.getItem(key);
    if (legacy) {
      localStorage.setItem(REFRESH_TOKEN_KEY, legacy);
      return legacy;
    }
  }
  return null;
};

const parseJwtPayload = (token) => {
  try {
    const [, payload] = String(token || '').split('.');
    if (!payload) return null;
    return JSON.parse(atob(payload.replace(/-/g, '+').replace(/_/g, '/')));
  } catch (e) {
    return null;
  }
};

const hasValidAccess = () => {
  const token = getAccess();
  if (!token) return false;
  const payload = parseJwtPayload(token);
  if (!payload?.exp) return true;
  const nowSeconds = Math.floor(Date.now() / 1000);
  return nowSeconds < payload.exp;
};

const setTokens = (access, refresh) => {
  if (access) {
    localStorage.setItem(ACCESS_TOKEN_KEY, access);
  }
  localStorage.setItem(REFRESH_TOKEN_KEY, refresh || '');
};

const clearTokens = () => {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
  LEGACY_ACCESS_TOKEN_KEYS.forEach((key) => localStorage.removeItem(key));
  LEGACY_REFRESH_TOKEN_KEYS.forEach((key) => localStorage.removeItem(key));
};

const PUBLIC_PATHS = new Set(['/', '/login', '/register']);

const redirectToLogin = () => {
  const pathname = window.location.pathname || '/';
  if (PUBLIC_PATHS.has(pathname)) return;
  window.location.replace('/login');
};

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

function resolvePathname(config) {
  const rawUrl = String(config?.url || '');
  if (!rawUrl) return '';
  const full = new URL(rawUrl, config.baseURL || API_BASE_URL);
  return full.pathname;
}

function shouldQueueRequest(config) {
  const method = String(config?.method || 'get').toLowerCase();
  if (method !== 'post') return false;
  const pathname = resolvePathname(config);
  if (pathname.startsWith('/api/auth/')) return false;
  if (pathname.startsWith('/api/ai/')) return false;
  return true;
}

function shouldSkipAuthRecovery(config) {
  const pathname = resolvePathname(config);
  return pathname.startsWith('/api/auth/login/') || pathname.startsWith('/api/auth/refresh/');
}

api.interceptors.request.use(async (config) => {
  if (config?.url && !/^https?:\/\//i.test(String(config.url || ''))) {
    const rawUrl = String(config.url || '').trim();
    if (rawUrl.startsWith('/api/')) {
      config.url = rawUrl.slice('/api/'.length);
    } else if (rawUrl.startsWith('/')) {
      config.url = rawUrl.slice(1);
    } else {
      config.url = rawUrl;
    }
  }
  const token = getAccess();
  const isDev = process.env.NODE_ENV === 'development';
  if (token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  if (isDev) {
    const finalUrl = new URL(String(config.url || ''), `${String(config.baseURL || API_BASE_URL).replace(/\/$/, '')}/`).toString();
    // eslint-disable-next-line no-console
    console.log('[API] final request URL', finalUrl);
    const pathname = resolvePathname(config);
    if (pathname.startsWith('/api/auth/me/')) {
      // eslint-disable-next-line no-console
      console.log('[API] /auth/me request token present?', !!token);
      // eslint-disable-next-line no-console
      console.log('[API] /auth/me final URL', finalUrl);
    }
  }

  if (navigator.onLine === false && shouldQueueRequest(config)) {
    const queuePayload = {
      url: new URL(config.url, config.baseURL || API_BASE_URL).toString(),
      method: String(config.method || 'post').toLowerCase(),
      body: config.data ?? null,
      headers: {
        ...(config.headers || {}),
      },
      createdAt: Date.now(),
      retries: 0,
    };
    await addRequest(queuePayload);

    config.adapter = async () => ({
      data: {
        offline: true,
      },
      status: 202,
      statusText: 'Accepted',
      headers: {},
      config,
      request: {},
    });
  }

  return config;
});

let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
  failedQueue.forEach((promise) => {
    if (error) {
      promise.reject(error);
    } else {
      promise.resolve(token);
    }
  });
  failedQueue = [];
};

api.interceptors.response.use(
  (response) => {
    const isDev = process.env.NODE_ENV === 'development';
    const pathname = resolvePathname(response.config || {});
    if (isDev && pathname.startsWith('/api/auth/me/')) {
      // eslint-disable-next-line no-console
      console.log('[API] /auth/me response', response.status, response.data);
    }
    return response;
  },
  (error) => {
    const originalRequest = error.config || {};

    if (
      error.response &&
      error.response.status === 401 &&
      !originalRequest._retry &&
      !shouldSkipAuthRecovery(originalRequest)
    ) {
      const refreshToken = getRefresh();
      if (!refreshToken) {
        clearTokens();
        redirectToLogin();
        return Promise.reject(error);
      }

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            originalRequest.headers = originalRequest.headers || {};
            originalRequest.headers.Authorization = `Bearer ${token}`;
            return api(originalRequest);
          })
          .catch((refreshError) => Promise.reject(refreshError));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      return new Promise((resolve, reject) => {
        axios
          .post(`${API_BASE_URL}/auth/refresh/`, { refresh: refreshToken })
          .then(({ data }) => {
            const newAccess = data.access;
            const newRefresh = data.refresh || refreshToken;
            if (!newAccess) {
              throw new Error('Refresh response missing access token');
            }
            setTokens(newAccess, newRefresh);
            originalRequest.headers = originalRequest.headers || {};
            originalRequest.headers.Authorization = `Bearer ${newAccess}`;
            processQueue(null, newAccess);
            resolve(api(originalRequest));
          })
          .catch((refreshError) => {
            processQueue(refreshError, null);
            clearTokens();
            redirectToLogin();
            reject(refreshError);
          })
          .finally(() => {
            isRefreshing = false;
          });
      });
    }

    return Promise.reject(error);
  }
);

const login = (payload) => api.post('/auth/login/', payload);

const register = async (payload) => {
  try {
    return await api.post('/auth/register/', payload);
  } catch (error) {
    const status = error?.response?.status;
    if (status === 404) {
      return api.post('/auth/signup/', payload);
    }
    throw error;
  }
};

const me = () => api.get('/auth/me/');

const getAdminLevels = () => api.get('/admin/levels/');
const getAdminSubjects = (levelId = null) =>
  api.get('/admin/subjects/', { params: levelId ? { level_id: levelId } : undefined });

const getAdminLessons = () => api.get('/admin/lessons/');
const getAdminLessonById = (id) => api.get(`/admin/lessons/${id}/`);
const createAdminLesson = (payload) => api.post('/admin/lessons/', payload);
const updateAdminLesson = (id, payload) => api.patch(`/admin/lessons/${id}/`, payload);
const deleteAdminLesson = (id) => api.delete(`/admin/lessons/${id}/`);

const getAdminExercises = (lessonId = null) =>
  api.get('/admin/exercises/', { params: lessonId ? { lesson_id: lessonId } : undefined });
const createAdminExercise = (payload) => api.post('/admin/exercises/', payload);
const updateAdminExercise = (id, payload) => api.patch(`/admin/exercises/${id}/`, payload);
const deleteAdminExercise = (id) => api.delete(`/admin/exercises/${id}/`);
const getAdminUsers = () => api.get('/admin/users/');

export {
  ACCESS_TOKEN_KEY,
  api as default,
  API_BASE_URL,
  clearTokens,
  createAdminExercise,
  createAdminLesson,
  deleteAdminExercise,
  deleteAdminLesson,
  getAccess,
  getAdminExercises,
  getAdminLessonById,
  getAdminLessons,
  getAdminLevels,
  getAdminSubjects,
  getAdminUsers,
  hasValidAccess,
  login,
  me,
  register,
  REFRESH_TOKEN_KEY,
  setTokens,
  updateAdminExercise,
  updateAdminLesson,
};
