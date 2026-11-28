# Learning — Red-Team Skills launch (2026-06-17)

**Feature:** open-source web-app red-team skills, agent-retrievable from Qdrant
**Tech:** Qdrant, Ollama `nomic-embed-text`, FORGE/P2A

## What was built
- 5 portable skills (Markdown + YAML frontmatter) for the recurring AI-built-app
  vuln classes: IDOR (A01), exposed billing keys (A05), contact-form abuse (A04),
  missing email verification (A07), plus the unrequested-protections meta-skill.
- Ingest path into a dedicated Qdrant collection `redteam_skills` (768-dim).
- Agent charter extended with `tier_6_web_app_surface`.
- P2A: classified **T2 — Parity-Plus** with an Advantage Delta.

## Learnings / gotchas
- Client/server version skew bites: a newer qdrant-client's `.search()` /
  `.query_points()` can fail against an older Qdrant server (removed / renamed
  routes → 404). When that happens, fall back to the raw REST
  `POST /collections/{c}/points/search` for queries. Upserts via the client
  still work.
- A pre-existing, generically named collection turned out to hold unrelated
  reference content despite its name — do NOT ingest operational skills into a
  collection that wasn't created for them. Keep `redteam_skills` separate.
- The embedding model may be tagged `nomic-embed-text:latest`; the bare name
  resolves.
- Retrieval sanity: each natural-language attack question returns its matching skill
  as top hit (0.58–0.72 cosine), well above the runner-up.

## Open questions
- Published to `Levite-Labs/levite-redteam-skills` (this repo).
- Whether to add an automated attack-replay harness (would push P2A toward T3).
