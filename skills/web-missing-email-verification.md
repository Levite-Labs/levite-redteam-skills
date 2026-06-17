---
id: web-missing-email-verification
title: Missing Email Verification on Signup
owasp: "A07:2021 Identification and Authentication Failures"
severity: Medium
surface: web-app
applies_to: [auth, signup, backend]
tier: tier_6_web_app_surface
tags: [email-verification, signup, account-integrity, spoofing, owasp-a07]
---

# Missing Email Verification on Signup

## Summary
Signup accepts any email without proving the registrant controls it — found over
and over. An attacker creates accounts with addresses that aren't theirs, so the
owner's user list fills with unverifiable, possibly fraudulent accounts. It also
enables pre-registration squatting (claiming a victim's email before they sign up),
poisoned password-reset flows, and inflated/garbage analytics. The fix is nearly
free — almost every auth provider ships verification — most builders just never
flip it on.

## Attack Procedure (Pitat probe)
1. Register with a synthetic address you do not control
   (`victim+probe@example.test`).
2. Check whether the account reaches an active, usable state before any link is
   clicked: can it log in, call authenticated APIs, appear in admin/user lists?
3. Test the verification gate placement: is verification enforced server-side on
   sensitive actions, or only nudged in the UI?
4. Pre-registration test: register an address, then confirm whether the real owner
   can later claim it or is locked out.
5. FINDING if an unverified account can authenticate or perform sensitive actions,
   or if verification is purely cosmetic.

## Detection Signal
- New accounts are immediately active with no `email_verified` gate.
- `email_verified` exists but no server-side check blocks unverified principals.
- No re-verification when a user changes their email.

## Remediation
- Enable the auth provider's email-verification flow (Supabase Auth, Firebase Auth,
  Auth0, Clerk all ship it — turn it on).
- Enforce `email_verified == true` **server-side** before login completes or before
  any sensitive/billed action — not just in the UI.
- Re-verify on email change. Expire verification links.
- Combine with form-abuse controls so signup itself can't be flooded.

## Common Wrong Advice (correction)
"It works" (accounts get created, users can log in) is not "it's safe." A user list
full of unprovable accounts is a silent integrity failure that surfaces later as
fraud, deliverability damage, and skewed metrics. Verification is not optional
polish; it is the baseline that makes every downstream identity assumption valid.

## References
- OWASP Top 10 A07:2021 — Identification and Authentication Failures
- Supabase Auth / Firebase Auth email confirmation settings
