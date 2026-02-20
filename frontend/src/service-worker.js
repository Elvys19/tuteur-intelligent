/* eslint-disable no-restricted-globals */

import { clientsClaim } from 'workbox-core';
import { ExpirationPlugin } from 'workbox-expiration';
import { precacheAndRoute, createHandlerBoundToURL } from 'workbox-precaching';
import { registerRoute } from 'workbox-routing';
import { StaleWhileRevalidate } from 'workbox-strategies';

clientsClaim();

precacheAndRoute(self.__WB_MANIFEST);

const fileExtensionRegexp = new RegExp('/[^/?]+\\.[^/]+$');
registerRoute(
  ({ request, url }) => {
    if (request.mode !== 'navigate') {
      return false;
    }
    if (url.pathname.startsWith('/_')) {
      return false;
    }
    if (url.pathname.match(fileExtensionRegexp)) {
      return false;
    }
    return true;
  },
  createHandlerBoundToURL(process.env.PUBLIC_URL + '/index.html')
);

registerRoute(
  ({ url }) => url.origin === self.location.origin && url.pathname.endsWith('.png'),
  new StaleWhileRevalidate({
    cacheName: 'images',
    plugins: [new ExpirationPlugin({ maxEntries: 50 })],
  })
);

const API_CACHE_NAME = 'api-cache-v1';
const ONE_DAY_SECONDS = 24 * 60 * 60;

const isApiCacheablePath = (pathname) =>
  pathname === '/api/levels/' ||
  pathname === '/api/subjects/' ||
  pathname === '/api/lessons/' ||
  pathname === '/api/exercises/' ||
  /^\/api\/lessons\/\d+\/$/.test(pathname);

const hasTokenInQuery = (searchParams) => {
  const suspicious = ['token', 'access', 'refresh', 'auth'];
  for (const [key, value] of searchParams.entries()) {
    const combined = `${key}=${value}`.toLowerCase();
    if (suspicious.some((part) => combined.includes(part))) {
      return true;
    }
  }
  return false;
};

registerRoute(
  ({ request, url }) =>
    request.method === 'GET' &&
    isApiCacheablePath(url.pathname) &&
    !url.pathname.startsWith('/api/auth/') &&
    !url.pathname.startsWith('/api/ai/') &&
    !hasTokenInQuery(url.searchParams),
  new StaleWhileRevalidate({
    cacheName: API_CACHE_NAME,
    plugins: [
      new ExpirationPlugin({
        maxEntries: 120,
        maxAgeSeconds: ONE_DAY_SECONDS,
      }),
    ],
  })
);

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});
