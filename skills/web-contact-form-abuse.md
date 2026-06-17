---
id: web-contact-form-abuse
title: Contact / Public Form Abuse
owasp: "A04:2021 Insecure Design"
severity: High
surface: web-app
applies_to: [frontend, backend, email, forms]
tier: tier_6_web_app_surface
tags: [rate-limiting, honeypot, captcha, behavioral, spam, email-bombing, owasp-a04]
---

# Contact / Public Form Abuse

## Summary
Public, unauthenticated form endpoints (contact, "request a demo", waitlist,
feedback) ship with no abuse protection on nearly every AI-built app. The endpoint
can be hammered to flood the owner's inbox, run up a transactional-email bill
(SendGrid/Resend/SES per-send cost), or use the form as an open relay for spam.

## Attack Procedure (Pitat probe)
1. Locate every unauthenticated POST endpoint backed by an email send or DB write.
2. Burst test: fire N requests in a tight loop from one origin. Record whether any
   throttle, challenge, or rejection appears.
3. Rotate source: repeat across many IPs (proxy pool / cloud egress). A real
   attacker rotates thousands of IPs — confirm whether IP-only limits collapse.
4. Shared-origin test: many requests from one IP simulating an office/campus NAT —
   confirm legitimate users are NOT collectively blocked.
5. Honeypot test: submit with the hidden field populated; a hardened form silently
   rejects it. Submit without it; a hardened form still demands a challenge.
6. Behavioral test: submit faster than a human could type, with identical payloads,
   missing browser headers, or no interaction timing — confirm these are scored.
7. FINDING if sustained sends succeed without honeypot rejection, challenge, or
   behavioral throttle.

## Detection Signal
- No 429 / challenge under burst, or trivially bypassed by changing IP.
- No hidden honeypot field; no CAPTCHA / Turnstile on the unauthenticated path.
- Throttling keyed solely on client IP.

## Remediation
Layer the controls — no single one holds:
- **Honeypot field**: hidden input that humans never fill; reject silently when set.
- **CAPTCHA / Turnstile / hCaptcha** on the unauthenticated submit path.
- **Behavioral limiting**: score submit cadence, payload similarity, interaction
  timing, and header fingerprint — throttle on behavior, not just IP.
- Per-account / per-session limits where identity exists.
- Cap and alert on outbound transactional-email volume at the provider.

## Common Wrong Advice (correction)
The popular fix going around — "rate limit by IP" — is necessary but insufficient
on its own, and is wrong in two directions:
- **False positives**: a whole office or campus shares one NAT IP, so IP limits
  block real users in bulk.
- **False negatives**: a real attacker rotates through thousands of IPs and sails
  past the limit.
What actually held up under testing: honeypot + CAPTCHA + behavioral limiting.
IP rate limiting is one layer, never the only layer.

## References
- OWASP Top 10 A04:2021 — Insecure Design
- OWASP Automated Threats — OAT-008 Credential/Form Abuse, OAT-016 Skewing
- Cloudflare Turnstile / hCaptcha; provider-side send-rate caps
