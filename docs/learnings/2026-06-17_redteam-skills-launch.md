# Learning — Red-Team Skills launch (2026-06-17)

**Feature:** open-source web-app red-team skills, agent-retrievable from Qdrant
**Tech:** Qdrant, Ollama `nomic-embed-text`, FORGE/P2A

## What was built
- 5 portable skills (Markdown + YAML frontmatter) for the recurring AI-built-app
  vuln classes: IDOR (A01), exposed billing keys (A05), contact-form abuse (A04),
  missing email verification (A07), plus the unrequested-protections meta-skill.
- Ingest path into a dedicated Qdrant collection `redteam_skills` (768-dim).
- Pitat charter extended with `tier_6_web_app_surface`.
- P2A: classified **T2 — Parity-Plus** with an Advantage Delta.

## Learnings / gotchas
- z-34 Qdrant is server **1.7.4**; qdrant-client 1.16.2 `.search()`/`.query_points()`
  fail (removed / new route → 404). Use the raw REST `POST /collections/{c}/points/search`
  for queries against this server. Upsert via the client still works.
- `skill_library` collection is **astrology book chunks despite its name** — do NOT
  ingest operational skills there. Keep `redteam_skills` separate.
- Embedding model on z-34 is tagged `nomic-embed-text:latest`; the bare name resolves.
- Retrieval sanity: each natural-language attack question returns its matching skill
  as top hit (0.58–0.72 cosine), well above the runner-up.

## Open questions
- Publish target repo: `Levite-Labs/levite-redteam-skills` (push pending credentials).
- Whether to add an automated attack-replay harness (would push P2A toward T3).
