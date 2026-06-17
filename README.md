# Levite Red-Team Skills

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

An open-source pack of **adversarial security skills** for testing AI-built web
apps, maintained by [Levite Labs](https://levite.live). Each skill is an
executable red-team probe: it tells an attacker (human or agent) exactly how to
test for a vulnerability class, how to recognize it, how to fix it, and which
popular advice about it is wrong.

These skills target the gap that breaks AI-built apps over and over: **the AI
builds exactly what was asked for and silently skips the protection nobody thought
to request.** "It works" and "it's safe" are different claims. Every breach hides
in that gap.

## Why this exists

Most "how to hack vibe-coded sites" advice is half-right in ways that leave you
exposed. This pack corrects the common mistakes inline (see each skill's
**Common Wrong Advice** section) and is grounded in field testing rather than a
viral checklist.

## The skills

| ID | Class | OWASP | Severity |
|----|-------|-------|----------|
| `web-broken-access-control-idor` | Broken Access Control / IDOR / BOLA | A01:2021 | Critical |
| `web-exposed-billing-keys` | Exposed billing & service keys in frontend | A05:2021 | Critical |
| `web-contact-form-abuse` | Contact / public form abuse | A04:2021 | High |
| `web-missing-email-verification` | Missing email verification on signup | A07:2021 | Medium |
| `web-unrequested-protections-audit` | Meta-pattern: the assumption nobody made | A04:2021 | High |

Start with `web-unrequested-protections-audit` — it is the lens; the other four are
the specific probes it dispatches to.

### Key corrections baked in

- **IDOR is the #1 risk, not key exposure.** The most-shared advice never mentions
  broken access control, yet it is the highest-impact finding in the wild.
- **Not all exposed keys matter.** Supabase/Firebase *anon* keys are designed to be
  public. Triage by billing/privilege impact — service-role and per-call provider
  keys (OpenAI/Anthropic) are the ones that drain accounts.
- **IP rate limiting alone is insufficient.** It blocks shared-NAT offices (false
  positives) and is trivially bypassed by IP rotation (false negatives). Layer
  honeypot + CAPTCHA + behavioral limiting.

## Skill format

Each file in [`skills/`](skills/) is Markdown with YAML frontmatter:

```yaml
---
id: web-broken-access-control-idor
title: Broken Access Control (IDOR)
owasp: "A01:2021 Broken Access Control"
severity: Critical
surface: web-app
applies_to: [api, backend, frontend]
tier: tier_6_web_app_surface
tags: [idor, bola, authorization, ...]
---
```

Body sections: **Summary · Attack Procedure · Detection Signal · Remediation ·
Common Wrong Advice · References**. The format is portable — drop the files into
any agent skill loader, or ingest them into a vector store for retrieval.

## Use as agent-retrievable skills (Qdrant)

The skills are designed to be retrieved at attack time by an adversarial agent.
[`ingest/ingest_redteam_skills.py`](ingest/ingest_redteam_skills.py) embeds each
skill (Ollama `nomic-embed-text`, 768-dim) and upserts it into a dedicated Qdrant
collection so a red-team agent can semantically pull the right probe for the
surface under test.

```bash
# dry run — parse + count, no embedding or upsert
python3 ingest/ingest_redteam_skills.py --dry-run

# ingest into Qdrant
python3 ingest/ingest_redteam_skills.py \
  --qdrant-url http://localhost:6333 \
  --ollama-url http://localhost:11434 \
  --collection redteam_skills
```

The collection is kept separate from any knowledge corpus — these are operational
skills, not reference content, and should not be mixed.

## Governance

This pack is classified under Levite's FORGE / Parity-to-Advantage (P2A) framework.
See [`docs/P2A-CLASSIFICATION.md`](docs/P2A-CLASSIFICATION.md) for the tier
classification and Advantage Delta.

## Contributing

New skills follow the same frontmatter + six-section body. Every skill MUST include
an **Attack Procedure** (the probe), a **Detection Signal**, a concrete
**Remediation**, and — where popular advice is wrong — a **Common Wrong Advice**
correction grounded in testing, not opinion. Open a PR.

## License

[Apache License 2.0](LICENSE) — Copyright 2026 Levite Labs. See [NOTICE](NOTICE).
