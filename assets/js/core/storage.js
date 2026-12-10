/* Safe client storage for non-sensitive preferences only. Authentication data belongs in secure server cookies. */
(function (window) {
  'use strict';
  const prefix = 'daneshkadeh:';
  const memory = new Map();
  function get(key, fallback = null) {
    try {
      const value = window.localStorage.getItem(prefix + key);
      return value === null ? fallback : JSON.parse(value);
    } catch (_) { return memory.has(key) ? memory.get(key) : fallback; }
  }
  function set(key, value) {
    memory.set(key, value);
    try { window.localStorage.setItem(prefix + key, JSON.stringify(value)); } catch (_) { /* storage may be unavailable */ }
    return value;
  }
  function remove(key) {
    memory.delete(key);
    try { window.localStorage.removeItem(prefix + key); } catch (_) { /* storage may be unavailable */ }
  }
  window.Daneshkadeh = window.Daneshkadeh || {};
  window.Daneshkadeh.storage = Object.freeze({ get, set, remove });
})(window);
