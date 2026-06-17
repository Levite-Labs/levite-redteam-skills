---
id: web-exposed-billing-keys
title: Exposed Billing & Service Keys in Frontend
owasp: "A05:2021 Security Misconfiguration"
severity: Critical
surface: web-app
applies_to: [frontend, build-artifacts, secrets]
tier: tier_6_web_app_surface
tags: [secrets, api-keys, service-role, openai-key, anon-key, usage-cap, owasp-a05]
---

# Exposed Billing & Service Keys in Frontend

## Summary
Not all exposed keys are equal, and conflating them is the most common mistake in
key-exposure advice. The keys that drain a bank account are the ones that bill per
call or bypass row security: provider keys (OpenAI, Anthropic, other LLM/compute
APIs) and **service-role** keys (Supabase `service_role`, Firebase Admin). Shipping
one of those to the browser with no usage cap is a five-hundred-dollar invoice
waiting to happen, or a full data breach via privilege bypass.

## Attack Procedure (Pitat probe)
1. Pull the deployed frontend bundle: view-source, sourcemaps, `main.*.js`,
   `__NEXT_DATA__`, inlined env (`NEXT_PUBLIC_*`, `VITE_*`), and network responses.
2. Grep for high-value patterns: `sk-`, `sk-ant-`, `sk_live_`, `service_role`,
   `eyJ...` JWTs with `"role":"service_role"`, `AIza...`, `xoxb-`, bearer tokens.
3. Classify every key found:
   - **Safe-by-design** (report as informational, NOT a finding): Supabase/Firebase
     **anon/publishable** keys — built for the frontend, gated by RLS/Security Rules.
   - **Critical** (FINDING): service-role keys, admin keys, and any per-call billed
     provider key (OpenAI/Anthropic/etc.).
4. For each critical key, attempt a single benign authenticated call to confirm it
   is live (synthetic prompt, smallest model, 1 token) — then stop. Confirm, don't
   abuse.
5. Check for a usage cap: is there any server-side budget/quota in front of the
   billed key? Absence of a cap is itself a High finding even when the key is
   server-side.

## Detection Signal
- A `service_role`/admin key or provider billing key resolves inside any
  client-reachable artifact.
- LLM/compute provider calls originate directly from the browser.
- No per-user / per-key spend cap or rate ceiling guards a billed key.

## Remediation
- Billed and privileged keys live **only** server-side (API route, edge function,
  worker). The browser calls your backend; your backend calls the provider.
- Set a hard usage cap at the provider dashboard AND an app-level budget guard
  (per-user quota + global ceiling) so a leak or abuse can't run unbounded.
- Rotate any key that ever touched a client bundle — assume compromised.
- Prefer restricted/scoped keys (e.g. Stripe restricted keys `rk_`) over full
  secret keys server-side too.
- Keep public anon/publishable keys public — but only with RLS/Security Rules
  actually enforced (see `web-broken-access-control-idor`).

## Common Wrong Advice (correction)
The viral post got this half right: it said "exposed keys = panic." Wrong framing.
Firebase and Supabase **anon** keys are *designed* to be public and ship in the
frontend; flagging them wastes the audit. The real targets are service-role keys
and per-call provider keys. Triage by key type and billing/privilege impact, not by
"a key is visible."

## References
- OWASP Top 10 A05:2021 — Security Misconfiguration
- Supabase: anon vs service_role key model; Row Level Security
- Stripe: restricted API keys (`rk_`) over secret keys (`sk_`)
