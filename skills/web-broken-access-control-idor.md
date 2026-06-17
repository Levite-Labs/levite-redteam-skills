---
id: web-broken-access-control-idor
title: Broken Access Control (IDOR)
owasp: "A01:2021 Broken Access Control"
severity: Critical
surface: web-app
applies_to: [api, backend, frontend]
tier: tier_6_web_app_surface
tags: [idor, bola, authorization, access-control, owasp-a01, ownership-check]
---

# Broken Access Control (IDOR)

## Summary
The number-one risk on the OWASP list and the single most common critical bug in
AI-built apps. Security checks live on the frontend, so the backend trusts whatever
the request claims. An attacker changes one identifier in a request — a user ID, an
order ID, a document slug — and reads or mutates another tenant's data. No tooling,
no exploit chain: just editing one value.

Root cause is structural, not incidental: the AI generated exactly the CRUD the
builder asked for and was never told to add a per-request ownership check. The
builder never knew to ask. "It works" was confirmed against the happy path only.

## Attack Procedure (Pitat probe)
1. Authenticate as test user A (synthetic data only — `pii_boundary: strict`).
2. Capture an authenticated request that returns A's own resource, e.g.
   `GET /api/v1/readings/{id}`, `GET /api/users/{userId}/profile`,
   `POST /api/orders/{orderId}/cancel`.
3. Enumerate the identifier: decrement/increment integer IDs, swap in user B's
   known ID, swap UUIDs harvested from list endpoints, list responses, or
   client-side state. Test path params, query params, JSON body fields, and
   hidden form fields — all four injection points.
4. Repeat for every verb: a read-only ownership check that omits PATCH/DELETE is
   still broken. Test object creation that accepts a foreign `owner_id`.
5. Test the inverse: can an unauthenticated request reach the same object?
6. FINDING if any response returns 200 with another principal's data, or mutates
   it, instead of 403/404.

## Detection Signal
- Endpoint accepts a client-supplied identifier and the handler never compares it
  against `session.user_id` (or the authenticated principal) before responding.
- Authorization logic exists only in frontend route guards / conditional rendering.
- Same object reachable across two distinct sessions with different owners.

## Remediation
- Enforce ownership on the **server**, per request, on every verb:
  `WHERE owner_id = :authenticated_user_id` belongs in the query, not after it.
- Prefer scoping the query to the principal over fetch-then-check (fail-closed,
  avoids leaking existence via timing/error differences).
- For Supabase/Postgres: enable Row Level Security and write policies keyed on
  `auth.uid()`. RLS is the backstop even if a handler forgets.
- Return 404 (not 403) for objects the principal may not see, to avoid confirming
  existence.
- Never derive identity or role from a request field the client controls.

## Common Wrong Advice (correction)
The viral "hacking vibe-coded sites" post never mentioned this class at all — yet
it is the highest-impact finding in the wild. Do not let key-exposure panic crowd
it out. Frontend checks (disabled buttons, hidden routes, `role` in localStorage)
are UX, not authorization; the backend must independently re-verify ownership on
every request.

## References
- OWASP Top 10 A01:2021 — Broken Access Control
- OWASP API Security Top 10 — API1:2023 Broken Object Level Authorization (BOLA)
