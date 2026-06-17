# Changelog

All notable changes to Levite Red-Team Skills are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-17

Initial open-source release by Levite Labs.

### Added
- Five web-app adversarial skills covering the most common failures in AI-built apps:
  - `web-broken-access-control-idor` (A01, Critical) — IDOR / BOLA ownership-check probe.
  - `web-exposed-billing-keys` (A05, Critical) — billing/service-key triage by impact.
  - `web-contact-form-abuse` (A04, High) — honeypot + CAPTCHA + behavioral testing.
  - `web-missing-email-verification` (A07, Medium) — signup identity-proof probe.
  - `web-unrequested-protections-audit` (A04, High) — meta-pattern lens over the four.
- Portable Markdown + YAML-frontmatter skill format (six-section body).
- `ingest/ingest_redteam_skills.py` — embeds and upserts skills into a dedicated
  Qdrant `redteam_skills` collection (Ollama `nomic-embed-text`, 768-dim).
- P2A classification + Advantage Delta (`docs/P2A-CLASSIFICATION.md`).
- Apache-2.0 LICENSE and NOTICE.

### Notes
- Corrects three widely-repeated pieces of "vibe-coded site" security advice: IDOR
  being omitted, blanket key-exposure panic, and IP-only rate limiting.
