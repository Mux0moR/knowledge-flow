#!/usr/bin/env python3
"""Initialize Qdrant collection and payload indexes for KnowledgeFlow (idempotent)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def qdrant_req(method: str, url: str, api_key: str = "", payload=None):
    cmd = ["curl", "-sS", "-w", "\n%{http_code}", "-X", method, "-H", "Content-Type: application/json"]
    if api_key:
        cmd += ["-H", f"api-key: {api_key}"]
    if payload is not None:
        cmd += ["-d", json.dumps(payload, ensure_ascii=False)]
    cmd.append(url)
    out = subprocess.check_output(cmd, text=True)
    body, code = out.rsplit("\n", 1)
    return int(code.strip()), body


def main():
    env = load_env()
    qdrant_url = env.get("QDRANT_URL", "http://localhost:6333").rstrip("/")
    collection = env.get("QDRANT_COLLECTION", "knowledgeflow_docs")
    dim = int(env.get("GEMINI_EMBEDDING_DIM", "768"))
    api_key = env.get("QDRANT_API_KEY", "")

    code, body = qdrant_req("GET", f"{qdrant_url}/collections/{collection}", api_key)
    if code == 200:
        print(f"[EXISTS] Qdrant collection '{collection}' at {qdrant_url}")
    elif code == 404:
        c2, b2 = qdrant_req(
            "PUT",
            f"{qdrant_url}/collections/{collection}",
            api_key,
            {"vectors": {"size": dim, "distance": "Cosine"}},
        )
        if c2 >= 400:
            raise RuntimeError(f"Failed to create collection: HTTP {c2} {b2}")
        print(f"[CREATED] Qdrant collection '{collection}' (size={dim}, Cosine)")
    else:
        raise RuntimeError(f"Unexpected response from Qdrant ({qdrant_url}): HTTP {code} {body}")

    for field in ("doc_id", "category", "department", "doc_type", "tags", "status"):
        c3, b3 = qdrant_req(
            "PUT",
            f"{qdrant_url}/collections/{collection}/index",
            api_key,
            {"field_name": field, "field_schema": "keyword"},
        )
        if c3 >= 400:
            raise RuntimeError(f"Index '{field}' failed: HTTP {c3} {b3}")
        print(f"[INDEX] {field} (keyword) -> OK")


if __name__ == "__main__":
    main()
