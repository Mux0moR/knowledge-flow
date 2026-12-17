#!/usr/bin/env python3
"""Create KnowledgeFlow tables in NocoDB (idempotent) and save table IDs to config/nocodb_tables.json."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env():
    env = {}
    env_path = ROOT / ".env"
    if not env_path.exists():
        print("ERROR: .env not found", file=sys.stderr)
        sys.exit(1)
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def noco_request(method: str, url: str, token: str, payload=None):
    cmd = [
        "curl", "-sS", "-w", "\n%{http_code}",
        "-X", method,
        "-H", f"xc-token: {token}",
        "-H", "Content-Type: application/json",
    ]
    if payload is not None:
        cmd += ["-d", json.dumps(payload, ensure_ascii=False)]
    cmd.append(url)
    out = subprocess.check_output(cmd, text=True)
    body, code = out.rsplit("\n", 1)
    code = int(code.strip())
    if code >= 400:
        raise RuntimeError(f"NocoDB {method} {url} -> HTTP {code}: {body[:500]}")
    return json.loads(body) if body.strip() else {}


TABLES = [
    {
        "table_name": "kb_documents",
        "title": "KB_Documents",
        "columns": [
            {"column_name": "doc_id", "title": "doc_id", "uidt": "SingleLineText", "pv": True},
            {"column_name": "title", "title": "title", "uidt": "SingleLineText"},
            {"column_name": "source_type", "title": "source_type", "uidt": "SingleLineText"},
            {"column_name": "source_uri", "title": "source_uri", "uidt": "SingleLineText"},
            {"column_name": "category", "title": "category", "uidt": "SingleLineText"},
            {"column_name": "department", "title": "department", "uidt": "SingleLineText"},
            {"column_name": "doc_type", "title": "doc_type", "uidt": "SingleLineText"},
            {"column_name": "tags", "title": "tags", "uidt": "SingleLineText"},
            {"column_name": "summary", "title": "summary", "uidt": "LongText"},
            {"column_name": "key_entities", "title": "key_entities", "uidt": "LongText"},
            {"column_name": "content_hash", "title": "content_hash", "uidt": "SingleLineText"},
            {"column_name": "version", "title": "version", "uidt": "Number"},
            {"column_name": "chunks_count", "title": "chunks_count", "uidt": "Number"},
            {"column_name": "status", "title": "status", "uidt": "SingleLineText"},
            {"column_name": "indexed_at", "title": "indexed_at", "uidt": "SingleLineText"},
        ],
    },
    {
        "table_name": "kb_query_logs",
        "title": "KB_Query_Logs",
        "columns": [
            {"column_name": "query_id", "title": "query_id", "uidt": "SingleLineText", "pv": True},
            {"column_name": "session_id", "title": "session_id", "uidt": "SingleLineText"},
            {"column_name": "user_email", "title": "user_email", "uidt": "SingleLineText"},
            {"column_name": "user_role", "title": "user_role", "uidt": "SingleLineText"},
            {"column_name": "question", "title": "question", "uidt": "LongText"},
            {"column_name": "detected_category", "title": "detected_category", "uidt": "SingleLineText"},
            {"column_name": "detected_tags", "title": "detected_tags", "uidt": "SingleLineText"},
            {"column_name": "answer_preview", "title": "answer_preview", "uidt": "LongText"},
            {"column_name": "sources_used", "title": "sources_used", "uidt": "LongText"},
            {"column_name": "top_score", "title": "top_score", "uidt": "Decimal"},
            {"column_name": "chunks_found", "title": "chunks_found", "uidt": "Number"},
            {"column_name": "answered", "title": "answered", "uidt": "Checkbox"},
            {"column_name": "latency_ms", "title": "latency_ms", "uidt": "Number"},
            {"column_name": "model_used", "title": "model_used", "uidt": "SingleLineText"},
            {"column_name": "created_at_iso", "title": "created_at_iso", "uidt": "SingleLineText"},
        ],
    },
    {
        "table_name": "kb_knowledge_gaps",
        "title": "KB_Knowledge_Gaps",
        "columns": [
            {"column_name": "gap_id", "title": "gap_id", "uidt": "SingleLineText", "pv": True},
            {"column_name": "question", "title": "question", "uidt": "LongText"},
            {"column_name": "user_email", "title": "user_email", "uidt": "SingleLineText"},
            {"column_name": "suggested_category", "title": "suggested_category", "uidt": "SingleLineText"},
            {"column_name": "best_score", "title": "best_score", "uidt": "Decimal"},
            {"column_name": "status", "title": "status", "uidt": "SingleLineText"},
            {"column_name": "notes", "title": "notes", "uidt": "LongText"},
            {"column_name": "created_at_iso", "title": "created_at_iso", "uidt": "SingleLineText"},
        ],
    },
    {
        "table_name": "kb_ingestion_logs",
        "title": "KB_Ingestion_Logs",
        "columns": [
            {"column_name": "run_id", "title": "run_id", "uidt": "SingleLineText", "pv": True},
            {"column_name": "doc_id", "title": "doc_id", "uidt": "SingleLineText"},
            {"column_name": "title", "title": "title", "uidt": "SingleLineText"},
            {"column_name": "action", "title": "action", "uidt": "SingleLineText"},
            {"column_name": "source_type", "title": "source_type", "uidt": "SingleLineText"},
            {"column_name": "chunks_indexed", "title": "chunks_indexed", "uidt": "Number"},
            {"column_name": "duration_ms", "title": "duration_ms", "uidt": "Number"},
            {"column_name": "details", "title": "details", "uidt": "LongText"},
            {"column_name": "created_at_iso", "title": "created_at_iso", "uidt": "SingleLineText"},
        ],
    },
    {
        "table_name": "kb_error_logs",
        "title": "KB_Error_Logs",
        "columns": [
            {"column_name": "error_id", "title": "error_id", "uidt": "SingleLineText", "pv": True},
            {"column_name": "workflow_id", "title": "workflow_id", "uidt": "SingleLineText"},
            {"column_name": "workflow_name", "title": "workflow_name", "uidt": "SingleLineText"},
            {"column_name": "execution_id", "title": "execution_id", "uidt": "SingleLineText"},
            {"column_name": "execution_url", "title": "execution_url", "uidt": "SingleLineText"},
            {"column_name": "failed_node", "title": "failed_node", "uidt": "SingleLineText"},
            {"column_name": "error_message", "title": "error_message", "uidt": "LongText"},
            {"column_name": "error_description", "title": "error_description", "uidt": "LongText"},
            {"column_name": "severity", "title": "severity", "uidt": "SingleLineText"},
            {"column_name": "status", "title": "status", "uidt": "SingleLineText"},
            {"column_name": "created_at_iso", "title": "created_at_iso", "uidt": "SingleLineText"},
        ],
    },
    {
        "table_name": "kb_config",
        "title": "KB_Config",
        "columns": [
            {"column_name": "key", "title": "key", "uidt": "SingleLineText", "pv": True},
            {"column_name": "value", "title": "value", "uidt": "SingleLineText"},
            {"column_name": "description", "title": "description", "uidt": "LongText"},
        ],
    },
]


def main():
    env = load_env()
    base_url = env["NOCODB_URL"].rstrip("/")
    base_id = env["NOCODB_BASE_ID"]
    token = env["NOCODB_API_TOKEN"]

    existing = noco_request("GET", f"{base_url}/api/v2/meta/bases/{base_id}/tables", token)
    by_title = {t["title"]: t for t in existing.get("list", [])}

    result = {}
    for spec in TABLES:
        title = spec["title"]
        if title in by_title:
            tbl = by_title[title]
            print(f"[EXISTS] {title} -> {tbl['id']}")
            result[title] = {"id": tbl["id"], "table_name": tbl["table_name"]}
        else:
            tbl = noco_request("POST", f"{base_url}/api/v2/meta/bases/{base_id}/tables", token, spec)
            print(f"[CREATED] {title} -> {tbl['id']}")
            result[title] = {"id": tbl["id"], "table_name": tbl["table_name"]}

    out_dir = ROOT / "config"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "nocodb_tables.json"
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved table map to {out_path}")

    # Seed KB_Config idempotently so workflows have zero hardcoded URLs, IDs, or thresholds
    cfg_tbl_id = result["KB_Config"]["id"]
    existing_cfg = noco_request("GET", f"{base_url}/api/v2/tables/{cfg_tbl_id}/records?limit=100", token).get("list", [])
    by_key = {r["key"]: r for r in existing_cfg if r.get("key")}

    defaults = [
        ("qdrant_url", "http://knowledgeflow_qdrant:6333", "Внутренний URL Qdrant в Docker-сети n8n-net"),
        ("qdrant_collection", env.get("QDRANT_COLLECTION", "knowledgeflow_docs"), "Имя векторной коллекции в Qdrant"),
        ("n8n_internal_url", "http://n8n:5678", "Внутренний URL n8n для межворкфлоу-вызовов"),
        ("gdrive_folder_id", env.get("GDRIVE_FOLDER_ID", "10lJImKtYLdFXywl_n_wHyQphK41i6AI3"), "ID папки Google Drive для автосинхронизации"),
        ("embedding_model", env.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001"), "Модель эмбеддингов Google Gemini"),
        ("embedding_dim", str(env.get("GEMINI_EMBEDDING_DIM", "768")), "Размерность векторов эмбеддингов"),
        ("min_rag_score", "0.45", "Минимальный порог косинусной близости Qdrant для RAG"),
        ("max_chunk_chars", "900", "Максимальный размер чанка документа в символах"),
    ]
    for k, v, desc in defaults:
        if k in by_key:
            print(f"[CONFIG EXISTS] {k} = {by_key[k].get('value')}")
        else:
            noco_request(
                "POST",
                f"{base_url}/api/v2/tables/{cfg_tbl_id}/records",
                token,
                {"key": k, "value": v, "description": desc},
            )
            print(f"[CONFIG SEEDED] {k} = {v}")


if __name__ == "__main__":
    main()
