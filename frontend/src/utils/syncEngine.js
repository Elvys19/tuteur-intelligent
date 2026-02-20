import axios from 'axios';
import { clearTokens, getAccess } from '../services/api';
import { deleteRequest, getAllRequests, updateRequest } from './offlineQueue';

let started = false;
let syncing = false;
const PUBLIC_PATHS = new Set(['/', '/login', '/register']);

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function replayQueue() {
  if (syncing || !navigator.onLine) return;
  syncing = true;
  try {
    const queue = await getAllRequests();
    for (const item of queue) {
      const retries = Number(item.retries || 0);
      if (retries > 5) {
        continue;
      }

      try {
        const token = getAccess();
        const headers = {
          'Content-Type': 'application/json',
          ...(item.headers || {}),
        };
        if (token) {
          headers.Authorization = `Bearer ${token}`;
        }

        await axios({
          url: item.url,
          method: item.method || 'post',
          data: item.body ?? null,
          headers,
          timeout: 30000,
        });
        await deleteRequest(item.id);
      } catch (err) {
        const status = err.response?.status;
        if (status === 401) {
          clearTokens();
          const pathname = window.location.pathname || '/';
          if (!PUBLIC_PATHS.has(pathname)) {
            window.location.replace('/login');
          }
          break;
        }
        if (status >= 500 && status <= 599) {
          await updateRequest(item.id, { retries: retries + 1 });
        }
      }

      await sleep(500);
    }
  } finally {
    syncing = false;
  }
}

export function startSyncEngine() {
  if (started) return;
  started = true;
  window.addEventListener('online', replayQueue);
  if (navigator.onLine) {
    replayQueue();
  }
}
