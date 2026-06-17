---
id: web-unrequested-protections-audit
title: Unrequested-Protections Audit (AI-Built App Meta-Pattern)
owasp: "A04:2021 Insecure Design"
severity: High
surface: web-app
applies_to: [methodology, threat-model, ai-built-apps]
tier: tier_6_web_app_surface
tags: [methodology, insecure-design, threat-model, assumption-gap, owasp-a04]
---

# Unrequested-Protections Audit (AI-Built App Meta-Pattern)

## Summary
The unifying root cause behind every other web-app finding in this tier: the AI
built exactly what was asked for and silently skipped the protection nobody thought
to request. The danger is never the code you can see — it is the assumption nobody
made. "It works" was verified against the happy path; "it's safe" was never tested.
This skill is the lens; the other tier-6 skills are the specific probes.

## Attack Procedure (Pitat probe)
For every feature, enumerate the protection the spec did NOT mention and test for
its absence. Walk the surface systematically:
1. **Every public endpoint** → is there abuse protection? (→ `web-contact-form-abuse`)
2. **Every signup / identity flow** → is control of the identity proven?
   (→ `web-missing-email-verification`)
3. **Every key / secret reachable from the client** → triage by billing/privilege
   impact. (→ `web-exposed-billing-keys`)
4. **Every object fetched/mutated by ID** → is ownership re-checked server-side on
   every verb? (→ `web-broken-access-control-idor`)
5. **Every "it works" demo** → re-run as a hostile, unauthorized, or rotating-origin
   actor. Confirm the negative path (403/404/429/reject), not just the 200.

The deliverable is a gap list: feature → unrequested protection → present/absent →
severity.

## Detection Signal
- A feature passes manual happy-path QA but no adversarial/negative-path test
  exists for it.
- Security depends on the client behaving (frontend-only checks, hidden UI).
- No threat model artifact maps features to the protections they require.

## Remediation
- Treat the absence of a stated protection as a finding, not a non-issue.
- Add negative-path acceptance criteria (Given a hostile actor / When … / Then
  reject) to the spec before code — fold security into the requirements so the AI
  is actually told to build it.
- Default-deny: new endpoints require auth + ownership + abuse controls unless an
  explicit, reviewed decision says otherwise.
- Run this audit as a gate before "done" — it is the entry point to tier-6.

## Common Wrong Advice (correction)
You don't need to be a security specialist to catch most of this, and a single
viral checklist won't cover it. The trap is equating "it works" with "it's safe" —
two completely different claims. Every breach in this tier hides in that gap. Probe
for what was never requested, not just what was.

## References
- OWASP Top 10 A04:2021 — Insecure Design (security requirements & threat modeling)
- OWASP Application Security Verification Standard (ASVS) — requirement coverage
