/* API-first HTTP client. Uses same-origin cookie sessions; never stores auth tokens in localStorage. */
(function (window) {
  'use strict';
  const root = window.Daneshkadeh = window.Daneshkadeh || {};
  const config = root.config || { apiBaseUrl: '/api/v1', requestTimeoutMs: 15000 };

  function readCookie(name) {
    const prefix = `${name}=`;
    const part = document.cookie.split('; ').find(item => item.startsWith(prefix));
    return part ? decodeURIComponent(part.slice(prefix.length)) : '';
  }

  async function request(path, options = {}) {
    const method = String(options.method || 'GET').toUpperCase();
    const url = /^https?:\/\//i.test(path) ? path : `${config.apiBaseUrl}/${String(path).replace(/^\//, '')}`;
    const headers = new Headers(options.headers || {});
    headers.set('Accept', 'application/json');
    const hasBody = options.body !== undefined && options.body !== null;
    if (hasBody && !(options.body instanceof FormData) && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json');
    }
    if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
      const csrf = readCookie('csrftoken');
      if (csrf) headers.set('X-CSRFToken', csrf);
    }

    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), config.requestTimeoutMs);
    if (options.signal) {
      if (options.signal.aborted) controller.abort();
      else options.signal.addEventListener('abort', () => controller.abort(), { once: true });
    }

    try {
      const response = await fetch(url, {
        method,
        headers,
        credentials: 'same-origin',
        signal: controller.signal,
        body: hasBody && typeof options.body !== 'string' && !(options.body instanceof FormData)
          ? JSON.stringify(options.body)
          : options.body
      });
      const contentType = response.headers.get('content-type') || '';
      const payload = response.status === 204 ? null
        : contentType.includes('application/json') ? await response.json()
        : await response.text();
      if (!response.ok) {
        const error = new Error(payload && typeof payload === 'object'
          ? (payload.detail || payload.message || `Request failed (${response.status})`)
          : `Request failed (${response.status})`);
        error.status = response.status;
        error.data = payload;
        throw error;
      }
      return payload;
    } catch (error) {
      if (error.name === 'AbortError') error.message = 'درخواست لغو شد یا زمان پاسخ‌گویی به پایان رسید.';
      throw error;
    } finally {
      window.clearTimeout(timeout);
    }
  }

  root.api = Object.freeze({
    get: (path, options = {}) => request(path, { ...options, method: 'GET' }),
    post: (path, body, options = {}) => request(path, { ...options, method: 'POST', body }),
    patch: (path, body, options = {}) => request(path, { ...options, method: 'PATCH', body }),
    put: (path, body, options = {}) => request(path, { ...options, method: 'PUT', body }),
    delete: (path, options = {}) => request(path, { ...options, method: 'DELETE' })
  });
})(window);
