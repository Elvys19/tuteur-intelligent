import axios from 'axios';
import * as SecureStore from 'expo-secure-store';

export const API_URL = process.env.EXPO_PUBLIC_API_URL || 'http://YOUR_LOCAL_IP:8000/api';

const TOKEN_KEYS = {
  access: 'access_token',
  refresh: 'refresh_token',
};

export async function getStoredToken(key) {
  return SecureStore.getItemAsync(key);
}

export async function setStoredTokens(access, refresh) {
  if (access) {
    await SecureStore.setItemAsync(TOKEN_KEYS.access, access);
  }
  if (refresh) {
    await SecureStore.setItemAsync(TOKEN_KEYS.refresh, refresh);
  }
}

export async function clearStoredTokens() {
  await SecureStore.deleteItemAsync(TOKEN_KEYS.access);
  await SecureStore.deleteItemAsync(TOKEN_KEYS.refresh);
}

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(async (config) => {
  const access = await getStoredToken(TOKEN_KEYS.access);
  if (access) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${access}`;
  }
  return config;
});

let isRefreshing = false;
let queue = [];

function resolveQueue(error, token = null) {
  queue.forEach((item) => {
    if (error) item.reject(error);
    else item.resolve(token);
  });
  queue = [];
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error?.config;
    if (!error?.response || error.response.status !== 401 || originalRequest?._retry) {
      return Promise.reject(error);
    }

    const refresh = await getStoredToken(TOKEN_KEYS.refresh);
    if (!refresh) {
      await clearStoredTokens();
      return Promise.reject(error);
    }

    if (isRefreshing) {
      return new Promise((resolve, reject) => {
        queue.push({ resolve, reject });
      }).then((token) => {
        originalRequest.headers.Authorization = `Bearer ${token}`;
        return api(originalRequest);
      });
    }

    isRefreshing = true;
    originalRequest._retry = true;

    try {
      const refreshClient = axios.create({
        baseURL: API_URL,
        headers: { 'Content-Type': 'application/json' },
      });
      const { data } = await refreshClient.post('/auth/refresh/', { refresh });
      const newAccess = data?.access;
      if (!newAccess) {
        throw new Error('Token invalide');
      }
      await setStoredTokens(newAccess, refresh);
      resolveQueue(null, newAccess);
      originalRequest.headers.Authorization = `Bearer ${newAccess}`;
      return api(originalRequest);
    } catch (refreshError) {
      resolveQueue(refreshError, null);
      await clearStoredTokens();
      return Promise.reject(refreshError);
    } finally {
      isRefreshing = false;
    }
  }
);

export default api;
