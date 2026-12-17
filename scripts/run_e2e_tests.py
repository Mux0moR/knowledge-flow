#!/usr/bin/env python3
"""
End-to-end verification suite for KnowledgeFlow (n8n + Gemini + Qdrant + NocoDB).
Tests:
  1. Multipart MD uploads + AI classification & tagging
  2. Exact duplicate detection (skipped_duplicate)
  3. Versioned document update (v1 -> v2, old vectors replaced)
  4. Real DOCX and PDF file extraction & indexing
  5. Web URL external source ingestion
  6. RAG Chat queries (including v2 updated facts, DOCX, PDF, category filter, and Knowledge Gap detection)
  7. Usage Analytics Report generation
Saves deliverables to docs/test_results.json and docs/sample_usage_report.md.
"""

import io
import json
import subprocess
import sys
import zipfile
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


def post_json(url: str, secret: str, payload: dict, timeout: int = 120):
    cmd = [
        "curl", "-sS", "-w", "\n%{http_code}",
        "-X", "POST",
        "--max-time", str(timeout),
        "-H", f"X-Webhook-Secret: {secret}",
        "-H", "Content-Type: application/json",
        "-d", json.dumps(payload, ensure_ascii=False),
        url,
    ]
    out = subprocess.check_output(cmd, text=True)
    body, code = out.rsplit("\n", 1)
    code = int(code.strip())
    try:
        parsed = json.loads(body) if body.strip() else {}
    except Exception:
        parsed = {"raw": body[:600]}
    return code, parsed


def post_file(url: str, secret: str, filepath: Path, fields: dict = None, timeout: int = 120):
    cmd = [
        "curl", "-sS", "-w", "\n%{http_code}",
        "-X", "POST",
        "--max-time", str(timeout),
        "-H", f"X-Webhook-Secret: {secret}",
        "-F", f"file=@{filepath}",
    ]
    for k, v in (fields or {}).items():
        if v is not None:
            cmd += ["-F", f"{k}={v}"]
    cmd.append(url)
    out = subprocess.check_output(cmd, text=True)
    body, code = out.rsplit("\n", 1)
    code = int(code.strip())
    try:
        parsed = json.loads(body) if body.strip() else {}
    except Exception:
        parsed = {"raw": body[:600]}
    return code, parsed


def make_sample_docx(path: Path):
    """Create a valid minimal DOCX file containing Russian corporate Finance policy text."""
    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '</Types>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        '</Relationships>'
    )
    paragraphs = [
        "Политика компенсации командировочных и представительских расходов KnowledgeFlow",
        "1. Суточные по России составляют 2 500 рублей в сутки, за рубежом — 70 евро в сутки.",
        "2. Лимит на проживание в отеле без дополнительного согласования: до 9 000 рублей за ночь в Москве и Санкт-Петербурге, до 6 500 рублей в регионах.",
        "3. Лимит на мелкие представительские расходы без предварительного согласования финансового директора составляет 15 000 рублей.",
        "4. Авансовый отчёт с чеками необходимо загрузить в систему 1С:Документооборот в течение 5 рабочих дней после возвращения из командировки.",
        "5. Возмещение расходов на карту сотрудника выполняется в течение 7 рабочих дней после утверждения отчёта. Контакт: finance@knowledgeflow.ru.",
    ]
    body_xml = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraphs)
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body_xml}</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", doc_xml)


def make_sample_pdf(path: Path):
    """Create a valid minimal ASCII/English PDF file for testing n8n PDF extraction."""
    # Standard Type1 Helvetica PDF (ASCII text guarantees clean extraction without embedded TTF)
    lines = [
        "KnowledgeFlow Employee Onboarding Checklist (First Day Guide)",
        "1. Obtain corporate laptop and YubiKey from IT Desk at 10:00.",
        "2. Activate corporate email, SSO, and WireGuard VPN access.",
        "3. Complete mandatory Information Security briefing within first 3 business days.",
        "4. Meet assigned onboarding buddy and review team roadmap in Jira.",
        "5. First salary advance is paid on the 25th of each month; main salary on the 10th.",
        "Contact onboarding coordinator: onboarding@knowledgeflow.ru",
    ]
    stream_lines = ["BT", "/F1 12 Tf", "50 750 Td", "18 TL"]
    for i, line in enumerate(lines):
        esc = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream_lines.append(f"({esc}) Tj" if i == 0 else f"T* ({esc}) Tj")
    stream_lines.append("ET")
    stream = "\n".join(stream_lines).encode("latin-1")

    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream\nendobj\n",
    ]
    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objs:
        offsets.append(buf.tell())
        buf.write(obj)
    xref_pos = buf.tell()
    buf.write(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.write(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1"))
    path.write_bytes(buf.getvalue())


def main():
    env = load_env()
    base = env["N8N_BASE_URL"].rstrip("/")
    secret = env["N8N_WEBHOOK_SECRET"]
    ingest_url = f"{base}/webhook/knowledgeflow-ingest"
    chat_url = f"{base}/webhook/knowledgeflow-chat"
    report_url = f"{base}/webhook/knowledgeflow-report"

    results = {"ingestion": [], "dedup_and_update": [], "formats": [], "queries": [], "report": {}}

    # Generate sample DOCX & PDF
    sample_dir = ROOT / "sample_docs"
    docx_path = sample_dir / "06_finance_travel_expenses.docx"
    pdf_path = sample_dir / "07_hr_onboarding_checklist.pdf"
    make_sample_docx(docx_path)
    make_sample_pdf(pdf_path)

    print("=== 1. Ingesting 5 Markdown Corporate Docs ===")
    md_files = [
        (sample_dir / "01_hr_vacation_and_remote_policy.md", "hr-vacation-policy"),
        (sample_dir / "02_it_vpn_and_security_guide.md", "it-vpn-security-guide"),
        (sample_dir / "03_sales_pricing_and_discounts.md", "sales-pricing-2026"),
        (sample_dir / "04_support_escalation_sla.md", "support-escalation-sla"),
        (sample_dir / "05_legal_contracts_and_nda.md", "legal-contracts-nda"),
    ]
    for fp, doc_id in md_files:
        code, res = post_file(ingest_url, secret, fp, {"doc_id": doc_id, "source_type": "file_upload"})
        print(f"  [{code}] {fp.name} -> action={res.get('action') or res.get('status')}, cat={res.get('category')}, v={res.get('version')}, chunks={res.get('chunks_indexed')}, tags={res.get('tags')}")
        results["ingestion"].append({"file": fp.name, "http": code, "response": res})

    print("\n=== 2. Testing Duplicate Detection (re-uploading v1 HR doc) ===")
    code, res = post_file(ingest_url, secret, md_files[0][0], {"doc_id": "hr-vacation-policy", "source_type": "file_upload"})
    print(f"  [{code}] Duplicate test -> status={res.get('status')}, v={res.get('version')}, msg={res.get('message')}")
    results["dedup_and_update"].append({"test": "duplicate_skip", "http": code, "response": res})

    print("\n=== 3. Testing Auto-Update (uploading v2 HR doc with same doc_id) ===")
    code, res = post_file(
        ingest_url, secret,
        sample_dir / "01_hr_vacation_and_remote_policy_v2.md",
        {"doc_id": "hr-vacation-policy", "source_type": "file_upload"},
    )
    print(f"  [{code}] Update v2 test -> action={res.get('action') or res.get('status')}, v={res.get('version')}, chunks={res.get('chunks_indexed')}")
    results["dedup_and_update"].append({"test": "version_update_v2", "http": code, "response": res})

    print("\n=== 4. Testing DOCX & PDF Extraction ===")
    for fp, doc_id in [(docx_path, "finance-travel-expenses"), (pdf_path, "hr-onboarding-checklist")]:
        code, res = post_file(ingest_url, secret, fp, {"doc_id": doc_id, "source_type": "file_upload"})
        print(f"  [{code}] {fp.name} -> action={res.get('action') or res.get('status')}, cat={res.get('category')}, chunks={res.get('chunks_indexed')}, tags={res.get('tags')}")
        results["formats"].append({"file": fp.name, "http": code, "response": res})

    print("\n=== 5. Testing External Web URL Ingestion ===")
    code, res = post_json(ingest_url, secret, {
        "doc_id": "ext-qdrant-overview",
        "title": "Qdrant Vector Database Overview (External Docs)",
        "source_url": "https://qdrant.tech/documentation/overview/",
        "source_type": "web_url",
    })
    print(f"  [{code}] Web URL -> action={res.get('action') or res.get('status')}, cat={res.get('category')}, chunks={res.get('chunks_indexed')}")
    results["formats"].append({"source_url": "https://qdrant.tech/documentation/overview/", "http": code, "response": res})

    print("\n=== 6. Running RAG Chat Tests ===")
    test_queries = [
        ("Q1_HR_Updated_v2", "Сколько оплачиваемых Sick Days положено сотруднику в год и сколько дней можно работать из-за рубежа?", None, "anna@knowledgeflow.ru", "employee"),
        ("Q2_IT_VPN_SLA", "Как подключить корпоративный VPN и какой SLA у ИТ-поддержки по критическим инцидентам?", None, "dev@knowledgeflow.ru", "developer"),
        ("Q3_Sales_Pricing", "Сколько стоит тариф Business и какую максимальную скидку менеджер может согласовать самостоятельно?", None, "sales@knowledgeflow.ru", "sales_manager"),
        ("Q4_DOCX_Finance", "Какой лимит на представительские расходы без согласования финдиректора и за сколько дней сдать авансовый отчёт?", None, "pm@knowledgeflow.ru", "manager"),
        ("Q5_PDF_Onboarding", "Что нужно сделать новому сотруднику в первый день и в какие числа выплачивается зарплата?", None, "newbie@knowledgeflow.ru", "employee"),
        ("Q6_Category_Filter_Legal", "Сколько рабочих дней юристы проверяют стандартный NDA с правками клиента?", "Legal", "sales@knowledgeflow.ru", "sales_manager"),
        ("Q7_Knowledge_Gap", "Какой пароль от гостевого Wi-Fi в переговорной на 5 этаже нового офиса в Казани?", None, "guest@knowledgeflow.ru", "employee"),
    ]
    for qname, question, cat_filter, email, role in test_queries:
        code, res = post_json(chat_url, secret, {
            "question": question,
            "category_filter": cat_filter,
            "session_id": f"e2e-{qname}",
            "user_email": email,
            "user_name": email.split("@")[0].capitalize(),
            "user_role": role,
            "history": [],
        })
        ans_short = str(res.get("answer", ""))[:180].replace("\n", " ")
        print(f"  [{code}] {qname}: answered={res.get('answered')}, cat={res.get('detected_category')}, top_score={res.get('top_score')}, latency={res.get('latency_ms')}ms")
        print(f"       answer: {ans_short}...")
        results["queries"].append({"test": qname, "question": question, "http": code, "response": res})

    print("\n=== 7. Generating Usage Analytics Report ===")
    code, rep = post_json(report_url, secret, {"requested_by": "e2e-test"})
    print(f"  [{code}] Report stats:", json.dumps(rep.get("stats", {}), ensure_ascii=False))
    results["report"] = {"http": code, "response": rep}

    docs_dir = ROOT / "docs"
    docs_dir.mkdir(exist_ok=True)
    (docs_dir / "test_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if rep.get("report_markdown"):
        (docs_dir / "sample_usage_report.md").write_text(rep["report_markdown"] + "\n", encoding="utf-8")
        print("\n--- Generated Report Preview ---")
        print(rep["report_markdown"])


if __name__ == "__main__":
    main()
