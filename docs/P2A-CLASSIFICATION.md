# P2A Classification — Levite Red-Team Skills

**Project:** Levite Red-Team Skills (open-source release)
**Owner (AFDG):** Pitat (levite-red-team) builds · TOoley (levite-audit) gates · Noonie (Levite) sponsors release
**Framework:** FORGE — pillar **SIGNAL** (Parity-to-Advantage)
**Authored with:** `doc-coauthoring` skill
**Date:** 2026-06-17

---

## Signal

Field testing of AI-built apps surfaced four vulnerability classes recurring almost
every time, plus a meta-pattern. The same week, a "how to hack vibe-coded sites"
post went viral with advice that was half-wrong in exposing ways. Two signals:
(1) AI-built apps ship with a predictable, testable security gap; (2) the public
remediation advice is materially incorrect. Both are worth building against.

## Classification: **T2 — Parity-Plus**

| Tier | Meaning | This project? |
|------|---------|---------------|
| T1 | Parity — match what competitors/standards already do | No — would be a plain OWASP checklist |
| **T2** | **Parity-Plus — standard substance, materially better delivery/correctness** | **Yes** |
| T3 | Category-creating — a new surface/market | No — does not overclaim a new category |

The **controls themselves are industry-standard parity**: ownership checks, secret
hygiene, layered form abuse defense, email verification are all established OWASP
practice. We do not pretend to invent them. The **plus** is in three deltas below.
Per FORGE, T2 requires Realize + Conceptualize ERC phases and a written Advantage
Delta (this document).

---

## Advantage Delta

What this delivers that the existing field (OWASP docs, security blog posts, the
viral checklist, generic linters) does not:

1. **Executable adversarial skills, not a checklist.** Each entry is a runnable
   probe with an explicit Attack Procedure, Detection Signal, and four injection
   points — authored to be retrieved by an adversarial *agent* at attack time, not
   read by a human once. No competing OWASP-mapped pack ships as agent-retrievable
   skills wired to a red-team agent and a vector store.

2. **Corrects the viral misinformation inline, grounded in testing.** Three
   widely-repeated errors are corrected where the practitioner meets them:
   - IDOR / broken access control is the **#1 risk** yet is omitted from the most-
     shared advice. We make it skill #1.
   - Blanket "exposed key = panic" is wrong; **anon keys are public by design.**
     We triage by billing/privilege impact.
   - **IP-only rate limiting** produces both false positives (shared NAT) and false
     negatives (IP rotation). We require layered honeypot + CAPTCHA + behavioral.
   The correction is a first-class section in every skill, not a footnote.

3. **Names and attacks the root cause, not just instances.** The
   `web-unrequested-protections-audit` meta-skill encodes the actual failure mode —
   *the AI built what was asked and skipped the protection nobody requested* — and
   dispatches to the specific probes. Generic scanners flag instances; this attacks
   the assumption gap that generates them.

### Competitor moat

OWASP publishes the standards; SAST/DAST tools scan for some of these; security
creators write threads. None packages OWASP-mapped, field-tested adversarial
**skills** as a portable, agent-retrievable, vector-ingestable open-source pack that
also corrects the dominant wrong advice. The moat is the **delivery surface +
correction quality**, defensible by keeping the skills field-validated and
agent-native.

---

## ERC gate status (T2 → Realize + Conceptualize)

| Phase | Required for T2 | Status |
|-------|-----------------|--------|
| Conceptualize | Spec of each skill (this pack's frontmatter + six-section body) | Done — 5 skills authored |
| Realize | Working artifact: skills + ingest path into retrieval | Done — `ingest/ingest_redteam_skills.py` + Qdrant `redteam_skills` |
| Validate | Red-team agent can retrieve the right skill for a surface | Verified via semantic query post-ingest |

## Does shipped work deliver the Advantage Delta?

- (1) Executable/agent-retrievable → shipped (ingest script + dedicated collection).
- (2) Inline corrections → shipped (Common Wrong Advice section in all five skills).
- (3) Root-cause meta-skill → shipped (`web-unrequested-protections-audit`).

## Re-classification triggers

Promote toward T3 only if the pack grows a genuinely new surface (e.g. an automated
attack-replay harness or a scoring standard the field lacks). Adding more
OWASP-mapped skills keeps it T2. Demote to T1 if the corrections become common
knowledge and the only remaining value is the checklist.
