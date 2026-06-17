#!/usr/bin/env python3
"""
Ingest Levite Red-Team Skills into a Qdrant collection for agent retrieval.

Each skill is a Markdown file in skills/ with YAML frontmatter. This script parses
the frontmatter + body, embeds the body via Ollama (nomic-embed-text, 768-dim),
and upserts one point per skill into a dedicated Qdrant collection.

The collection is intentionally separate from any knowledge/reference corpus —
these are operational skills retrieved by an adversarial agent at attack time.

Usage:
    python3 ingest/ingest_redteam_skills.py --dry-run
    python3 ingest/ingest_redteam_skills.py \
        --qdrant-url http://localhost:6333 \
        --ollama-url http://localhost:11434 \
        --collection redteam_skills

Requirements:
    pip install qdrant-client httpx
    Ollama running with nomic-embed-text pulled.
"""

import argparse
import hashlib
import logging
import sys
import time
from pathlib import Path

try:
    import httpx
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, PointStruct, VectorParams
except ImportError as e:  # pragma: no cover - dependency guard
    print(f"Missing dependency: {e}")
    print("pip install qdrant-client httpx")
    raise

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("ingest_redteam_skills")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = PROJECT_ROOT / "skills"

DEFAULT_QDRANT_URL = "http://localhost:6333"
DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_COLLECTION = "redteam_skills"
EMBED_MODEL = "nomic-embed-text"
EMBED_DIM = 768
SOURCE_TAG = "LeviteRedTeamSkills"
# nomic-embed-text handles long inputs; cap defensively well under its window.
MAX_EMBED_CHARS = 6000

# Scalar frontmatter keys we surface as payload fields.
SCALAR_KEYS = ("id", "title", "owasp", "severity", "surface", "tier")
# Flow-list frontmatter keys (e.g. tags: [a, b, c]).
LIST_KEYS = ("applies_to", "tags")


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    """Split a `---`-delimited YAML frontmatter block from the body.

    Supports the small frontmatter subset this pack uses: quoted/unquoted scalars
    and inline flow lists `[a, b]`. Returns (frontmatter_dict, body_markdown).
    """
    if not raw.startswith("---"):
        return {}, raw
    end = raw.find("\n---", 3)
    if end == -1:
        return {}, raw
    block = raw[3:end].strip("\n")
    body = raw[end + 4:].lstrip("\n")

    fm: dict = {}
    for line in block.splitlines():
        line = line.rstrip()
        if not line or line.lstrip().startswith("#") or ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip()
        if val.startswith("[") and val.endswith("]"):
            items = [v.strip().strip("'\"") for v in val[1:-1].split(",")]
            fm[key] = [v for v in items if v]
        else:
            fm[key] = val.strip("'\"")
    return fm, body


def load_skills(skills_dir: Path) -> list[dict]:
    skills = []
    for path in sorted(skills_dir.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(raw)
        skill_id = fm.get("id") or path.stem
        skills.append({
            "file": path.name,
            "frontmatter": fm,
            "id": skill_id,
            "body": body,
            "embed_text": f"{fm.get('title', skill_id)}\n\n{body}",
        })
    return skills


def build_payload(skill: dict) -> dict:
    fm = skill["frontmatter"]
    payload = {
        "source": SOURCE_TAG,
        "skill_id": skill["id"],
        "file": skill["file"],
        "text": skill["body"][:MAX_EMBED_CHARS * 2],
    }
    for k in SCALAR_KEYS:
        if k in fm:
            payload[k] = fm[k]
    for k in LIST_KEYS:
        if k in fm:
            payload[k] = fm[k]
    return payload


def make_point_id(skill_id: str) -> int:
    """Stable u64 point ID derived from the skill id (idempotent upserts)."""
    return int(hashlib.md5(skill_id.encode()).hexdigest()[:16], 16)


def embed(text: str, client: httpx.Client, ollama_url: str) -> list[float]:
    resp = client.post(
        f"{ollama_url}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text[:MAX_EMBED_CHARS]},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["embedding"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest red-team skills into Qdrant")
    parser.add_argument("--qdrant-url", default=DEFAULT_QDRANT_URL)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    parser.add_argument("--collection", default=DEFAULT_COLLECTION)
    parser.add_argument("--skills-dir", default=str(SKILLS_DIR))
    parser.add_argument("--dry-run", action="store_true",
                        help="Parse and count only — no embedding or upsert")
    parser.add_argument("--recreate", action="store_true",
                        help="Drop and recreate the collection first")
    args = parser.parse_args()

    skills_dir = Path(args.skills_dir)
    if not skills_dir.is_dir():
        log.error("Skills dir not found: %s", skills_dir)
        return 1

    skills = load_skills(skills_dir)
    if not skills:
        log.error("No skill .md files found in %s", skills_dir)
        return 1
    log.info("Loaded %d skills from %s", len(skills), skills_dir)
    for s in skills:
        fm = s["frontmatter"]
        log.info("  %-38s %-10s %s", s["id"], fm.get("severity", "?"), fm.get("owasp", ""))

    if args.dry_run:
        log.info("Dry run — would upsert %d points (%d-dim %s) into '%s'",
                 len(skills), EMBED_DIM, EMBED_MODEL, args.collection)
        return 0

    qdrant = QdrantClient(url=args.qdrant_url, timeout=60)

    if args.recreate:
        try:
            qdrant.delete_collection(args.collection)
            log.info("Deleted existing collection: %s", args.collection)
        except Exception:
            pass

    existing = [c.name for c in qdrant.get_collections().collections]
    if args.collection not in existing:
        qdrant.create_collection(
            collection_name=args.collection,
            vectors_config=VectorParams(size=EMBED_DIM, distance=Distance.COSINE),
        )
        log.info("Created collection: %s (%d-dim, COSINE)", args.collection, EMBED_DIM)

    client = httpx.Client(timeout=120)
    points, errors = [], 0
    start = time.time()
    for s in skills:
        try:
            vec = embed(s["embed_text"], client, args.ollama_url)
            if len(vec) != EMBED_DIM:
                raise ValueError(f"embedding dim {len(vec)} != {EMBED_DIM}")
            points.append(PointStruct(
                id=make_point_id(s["id"]),
                vector=vec,
                payload=build_payload(s),
            ))
        except Exception as e:
            errors += 1
            log.warning("Embed failed for %s: %s", s["id"], e)
    client.close()

    if not points:
        log.error("No points embedded — aborting (errors=%d)", errors)
        return 1

    qdrant.upsert(collection_name=args.collection, points=points, wait=True)
    try:
        count = qdrant.get_collection(args.collection).points_count
    except Exception:
        count = "?"
    log.info("Done in %.1fs. Upserted %d/%d (errors=%d). Collection '%s' now has %s points.",
             time.time() - start, len(points), len(skills), errors, args.collection, count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
