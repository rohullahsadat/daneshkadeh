# Daneshkadeh – Architecture baseline

## Product direction
Daneshkadeh is a multilingual learning marketplace. The first delivery target is the complete Academy experience. Code Studio and the other platform modules follow only after the Academy and its backend are stable.

## Frontend principles
- Preserve the approved HTML/CSS/Vanilla JavaScript design during the Academy foundation phase.
- Keep page markup, page behavior, shared UI, and feature services separate.
- New Academy features must use the shared `Daneshkadeh` runtime and service boundaries under `assets/js/core/`.
- UI language (`fa`, `ps`, `en`) is independent from course content language and the language requested from Dani AI.
- Persian/Dari and Pashto are RTL; English is LTR. Never infer content language from page direction.
- Store only non-sensitive preferences in browser storage. Authentication must use secure, HttpOnly server-managed cookies and CSRF protection.
- Do not bind pages directly to demo arrays or hard-code API URLs in components. Use feature services.

## Backend contract
- Django + Django REST Framework + PostgreSQL.
- Versioned API prefix: `/api/v1/`.
- Academy resources should be exposed as paginated endpoints, beginning with `/courses/`, `/categories/`, `/instructors/`, `/enrollments/`, `/lessons/`, `/reviews/` and `/certificates/`.
- Use stable IDs/UUIDs, server-side filtering/search/sorting, explicit permissions, validation, and consistent error responses.
- API response fields and serializers must be documented before the frontend switches from demo data.
- Use secure cookie-based sessions for the web client; mobile clients will use a separately designed secure authentication flow against the same API.

## Mobile readiness
- Keep the frontend independent of server-rendered business logic.
- All business operations go through the versioned API/service layer.
- Avoid browser-only assumptions in domain logic; isolate browser storage and navigation behind shared adapters.
- The future mobile app can reuse the API, authorization rules, data contracts, and localization content. It will not reuse HTML/CSS directly.

## Security baseline
- No real credentials, API secrets, or access tokens in source code or localStorage.
- Validate all inputs on the server; client validation is for usability only.
- Enforce authorization on every protected endpoint, not only by hiding UI controls.
- Use CSRF protection for cookie-authenticated unsafe requests, rate limits for authentication and sensitive actions, upload validation, audit logs, and secure deployment settings.
- Code execution must run in isolated disposable sandboxes, never inside the Django web process.

## Current implementation status
The existing project is a frontend prototype. The shared runtime added in v0.2 establishes configuration, an API client, safe preference storage, and an Academy course service boundary. The backend is not yet present or connected.
