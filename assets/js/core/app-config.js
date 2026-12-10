/* Central runtime configuration. Override before this file only when deploying. */
(function (window) {
  'use strict';
  const supplied = window.DANESHKadeh_ENV || {};
  const config = Object.freeze({
    appName: 'Daneshkadeh',
    appVersion: '0.2.0',
    defaultLanguage: 'fa',
    supportedLanguages: Object.freeze(['fa', 'ps', 'en']),
    apiBaseUrl: String(supplied.apiBaseUrl || '/api/v1').replace(/\/$/, ''),
    environment: supplied.environment || 'demo',
    demoFallback: supplied.demoFallback !== false,
    requestTimeoutMs: Number(supplied.requestTimeoutMs || 15000)
  });
  window.Daneshkadeh = window.Daneshkadeh || {};
  window.Daneshkadeh.config = config;
})(window);
