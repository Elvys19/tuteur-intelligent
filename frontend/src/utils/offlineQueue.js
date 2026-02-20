const DB_NAME = 'tuteur_offline_db';
const STORE_NAME = 'requests';
const DB_VERSION = 1;

function openDb() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, DB_VERSION);
    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: 'id', autoIncrement: true });
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

function runReadWrite(operation) {
  return openDb().then(
    (db) =>
      new Promise((resolve, reject) => {
        const tx = db.transaction(STORE_NAME, 'readwrite');
        const store = tx.objectStore(STORE_NAME);
        operation(store, resolve, reject);
        tx.onerror = () => reject(tx.error);
      })
  );
}

function runReadOnly(operation) {
  return openDb().then(
    (db) =>
      new Promise((resolve, reject) => {
        const tx = db.transaction(STORE_NAME, 'readonly');
        const store = tx.objectStore(STORE_NAME);
        operation(store, resolve, reject);
        tx.onerror = () => reject(tx.error);
      })
  );
}

export function addRequest(req) {
  const payload = {
    url: req.url,
    method: req.method,
    body: req.body ?? null,
    headers: req.headers ?? {},
    createdAt: req.createdAt ?? Date.now(),
    retries: Number(req.retries || 0),
  };

  return runReadWrite((store, resolve, reject) => {
    const request = store.add(payload);
    request.onsuccess = () => resolve({ ...payload, id: request.result });
    request.onerror = () => reject(request.error);
  });
}

export function getAllRequests() {
  return runReadOnly((store, resolve, reject) => {
    const request = store.getAll();
    request.onsuccess = () => {
      const rows = Array.isArray(request.result) ? request.result : [];
      rows.sort((a, b) => Number(a.createdAt || 0) - Number(b.createdAt || 0));
      resolve(rows);
    };
    request.onerror = () => reject(request.error);
  });
}

export function deleteRequest(id) {
  return runReadWrite((store, resolve, reject) => {
    const request = store.delete(id);
    request.onsuccess = () => resolve(true);
    request.onerror = () => reject(request.error);
  });
}

export function clearQueue() {
  return runReadWrite((store, resolve, reject) => {
    const request = store.clear();
    request.onsuccess = () => resolve(true);
    request.onerror = () => reject(request.error);
  });
}

export function countRequests() {
  return runReadOnly((store, resolve, reject) => {
    const request = store.count();
    request.onsuccess = () => resolve(Number(request.result || 0));
    request.onerror = () => reject(request.error);
  });
}

export function updateRequest(id, updates) {
  return runReadWrite((store, resolve, reject) => {
    const getReq = store.get(id);
    getReq.onsuccess = () => {
      const current = getReq.result;
      if (!current) {
        resolve(null);
        return;
      }
      const next = { ...current, ...updates, id: current.id };
      const putReq = store.put(next);
      putReq.onsuccess = () => resolve(next);
      putReq.onerror = () => reject(putReq.error);
    };
    getReq.onerror = () => reject(getReq.error);
  });
}
