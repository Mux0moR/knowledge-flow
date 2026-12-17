#!/usr/bin/env python3
"""
Generate 6 realistic Russian corporate orders, regulations, instructions, and reference tables
(DOCX, PDF, MD, TXT, CSV), upload them to Google Drive folder 10lJImKtYLdFXywl_n_wHyQphK41i6AI3
using the existing n8n Google Drive credential (lVxTxuYMDhDaVQqN), and remove the temporary helper workflow.
"""

import io
import json
import subprocess
import sys
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_DIR = ROOT / "sample_docs" / "gdrive_seed"
FOLDER_ID = "10lJImKtYLdFXywl_n_wHyQphK41i6AI3"


def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def n8n_api(env, method: str, path: str, payload=None):
    base = env["N8N_BASE_URL"].rstrip("/")
    key = env["N8N_API_KEY"]
    cmd = [
        "curl", "-sS", "-w", "\n%{http_code}",
        "-X", method,
        "-H", f"X-N8N-API-KEY: {key}",
        "-H", "Content-Type: application/json",
    ]
    if payload is not None:
        cmd += ["-d", json.dumps(payload, ensure_ascii=False)]
    cmd.append(f"{base}{path}")
    out = subprocess.check_output(cmd, text=True)
    body, code = out.rsplit("\n", 1)
    code = int(code.strip())
    if code >= 400:
        raise RuntimeError(f"n8n {method} {path} -> HTTP {code}: {body[:500]}")
    return json.loads(body) if body.strip() else {}


def write_docx(path: Path, paragraphs: list[str]):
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
    def esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    body_xml = "".join(f"<w:p><w:r><w:t>{esc(p)}</w:t></w:r></w:p>" for p in paragraphs)
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body_xml}</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", doc_xml)


def write_pdf(path: Path, lines: list[str]):
    stream_lines = ["BT", "/F1 11 Tf", "45 760 Td", "16 TL"]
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


def generate_seed_files() -> list[Path]:
    SEED_DIR.mkdir(parents=True, exist_ok=True)
    files = []

    # 1. Приказ (DOCX) — Пропускной режим, работа офиса и выдача оборудования
    f1 = SEED_DIR / "Приказ_042-ОД_О_пропускном_режиме_и_выдаче_оборудования_2026.docx"
    write_docx(f1, [
        "ООО «НоуледжФлоу» (KnowledgeFlow)",
        "ПРИКАЗ № 042-ОД от 15.02.2026 г. «О пропускном режиме, графике работы офиса и выдаче оборудования»",
        "В целях обеспечения безопасности и единого порядка доступа в офис г. Москвы (БЦ «Горизонт», 8 этаж) ПРИКАЗЫВАЮ:",
        "1. Установить режим доступа в офис по электронным RFID-пропускам с 08:00 до 22:00 по рабочим дням. Доступ в выходные и праздничные дни оформляется через служебную записку в Service Desk минимум за 24 часа.",
        "2. Гостевые пропуска оформляются через бота @kf_office_bot не позднее чем за 2 часа до визита (необходимо указать ФИО гостя и номер паспорта).",
        "3. Выдача корпоративных ноутбуков, мониторов и гарнитур фиксируется актом приёма-передачи в ИТ-отделе. Срок плановой замены рабочего ноутбука составляет 3 года (36 месяцев).",
        "4. При утере электронного пропуска сотрудник обязан уведомить службу безопасности (security@knowledgeflow.ru) в течение 2 часов. Штраф за повторное восстановление утерянного пропуска — 1 500 рублей.",
        "5. Контроль исполнения настоящего приказа возложить на руководителя административно-хозяйственного отдела Смирнову Е.А.",
    ])
    files.append(f1)

    # 2. Регламент ИБ (DOCX) — Коммерческая тайна и работа с ИИ-инструментами
    f2 = SEED_DIR / "Регламент_ИБ-07_Коммерческая_тайна_и_использование_ИИ.docx"
    write_docx(f2, [
        "РЕГЛАМЕНТ ИНФОРМАЦИОННОЙ БЕЗОПАСНОСТИ ИБ-07 (редакция 3.0 от 01.03.2026)",
        "Тема: Защита коммерческой тайны, классификация данных и правила использования ИИ-сервисов",
        "1. Классификация информации компании KnowledgeFlow:",
        "- Уровень L1 (Публичная): маркетинговые материалы, публичные тарифы, документация API.",
        "- Уровень L2 (Внутренняя): инструкции, приказы, регламенты, расписание релизов — разрешена загрузка в корпоративную базу знаний KnowledgeFlow AI.",
        "- Уровень L3 (Конфиденциальная / КТ): исходный код, финансовая отчётность, базы клиентов, персональные данные, ключи API — ЗАПРЕЩЕНО загружать в публичные внешние чат-боты.",
        "2. Правила использования ИИ-инструментов:",
        "- Для работы с внутренними документами (L2) сотрудники обязаны использовать корпоративный портал Open WebUI (KnowledgeFlow AI).",
        "- Запрещается передавать токены доступа, пароли, приватные SSH-ключи и неочищенные выгрузки ПДн клиентов в сторонние сервисы.",
        "3. Инциденты утечки данных:",
        "- При подозрении на утечку конфиденциальных данных или фишинг необходимо немедленно сообщить в SOC на почту soc@knowledgeflow.ru или по внутреннему номеру 1911 (время первичной реакции SOC — 10 минут).",
    ])
    files.append(f2)

    # 3. Приказ о премировании и KPI (TXT)
    f3 = SEED_DIR / "Приказ_118-К_О_квартальном_премировании_и_KPI_2026.txt"
    f3.write_text(
        """ООО «НоуледжФлоу» (KnowledgeFlow)
ПРИКАЗ № 118-К от 10.01.2026 г.
«Об утверждении Положения о квартальном премировании и расчёте KPI на 2026 год»

1. Размер целевой квартальной премии:
   - Для специалистов уровня Middle/Senior и руководителей групп: до 20% от квартального оклада.
   - Для менеджеров отдела продаж: фиксированная часть + комиссия 8% от суммы новых годовых контрактов (тариф Business и Enterprise).
   - Для инженеров поддержки L1–L3: до 15% от квартального оклада при соблюдении SLA >= 97%.

2. Условия начисления премии:
   - Выполнение личных KPI не менее чем на 80% (при выполнении 80–99% премия рассчитывается пропорционально, при >= 100% — в полном объёме, при >= 120% применяется повышающий коэффициент 1.25).
   - Отсутствие дисциплинарных взысканий и просроченных обязательных обучений по ИБ в отчётном квартале.

3. Сроки выплаты:
   - Оценка KPI закрывается до 10-го числа месяца, следующего за отчётным кварталом.
   - Выплата квартальной премии производится 20-го числа месяца, следующего за отчётным кварталом (вместе с расчётным листком в HR-портале).

4. Бюджет на обучение и сертификацию:
   - Каждому сотруднику после прохождения испытательного срока (3 месяца) выделяется годовой бюджет на профильное обучение и конференции в размере 60 000 рублей.
""",
        encoding="utf-8",
    )
    files.append(f3)

    # 4. Инструкция по охране труда и действиям при ЧС (MD)
    f4 = SEED_DIR / "Инструкция_ИОТ-12_Охрана_труда_и_пожарная_безопасность.md"
    f4.write_text(
        """# Инструкция ИОТ-12: Охрана труда и действия при пожарной тревоге (ред. 2026)

## 1. Общие требования охраны труда
- Первичный инструктаж по охране труда и пожарной безопасности проводится в **первый рабочий день** сотрудника до допуска к рабочему месту.
- Повторный инструктаж для офисных сотрудников проводится **1 раз в 12 месяцев** (в электронном виде в учебном портале).
- Рекомендуемый перерыв при непрерывной работе за монитором: **10 минут каждые 2 часа**.

## 2. Действия при срабатывании пожарной сигнализации в офисе (БЦ «Горизонт», 8 этаж)
1. Немедленно прекратите работу; личные вещи и технику забирать **запрещено** (возьмите только документы и телефон, если они под рукой).
2. Пользоваться лифтами во время пожарной тревоги **категорически запрещено**.
3. Спуститесь по эвакуационной лестнице №2 (восточное крыло, возле переговорной «Байкал») или №1 (западное крыло).
4. Сбор всех сотрудников осуществляется на открытой парковке **«Зона Сбора B»** (в 50 метрах напротив главного входа БЦ).
5. Ответственный за перекличку отдела обязан доложить о наличии всех сотрудников координатору ЧС в течение **10 минут** после эвакуации.

## 3. Экстренные контакты
- Единый номер экстренных служб: **112**
- Диспетчерская БЦ «Горизонт» (круглосуточно): **+7 (495) 000-88-11**
- Аптечки первой помощи расположены на кухне (8 этаж) и на ресепшене.
""",
        encoding="utf-8",
    )
    files.append(f4)

    # 5. Техническая инструкция SOP-09 (PDF) — Backup, DR и релизы
    f5 = SEED_DIR / "SOP-09_Backup_DR_and_Release_Windows_2026.pdf"
    write_pdf(f5, [
        "KnowledgeFlow Operations Standard SOP-09 (Effective: 2026-03-01)",
        "Title: Production Backup, Disaster Recovery (DR) and Release Windows",
        "1. Automated Backups:",
        "   - PostgreSQL and NocoDB databases: daily full snapshot at 03:00 UTC + WAL archiving every 15 min.",
        "   - Qdrant vector snapshots: daily at 04:00 UTC, retained for 30 days in encrypted S3 bucket.",
        "2. Recovery Objectives:",
        "   - RPO (Recovery Point Objective): maximum 15 minutes for transactional databases.",
        "   - RTO (Recovery Time Objective): maximum 2 hours for full production service restoration.",
        "3. Release Windows and Change Freeze:",
        "   - Standard production releases: Tuesday and Thursday, 10:00 - 16:00 MSK.",
        "   - Friday Change Freeze: non-critical deployments are strictly prohibited on Fridays after 12:00 MSK.",
        "   - Emergency hotfixes require written approval from CTO or Head of DevOps in #prod-releases.",
        "4. Contact: devops@knowledgeflow.ru | On-call pager: PagerDuty KF-Prod",
    ])
    files.append(f5)

    # 6. Таблица-справочник лимитов согласования закупок (CSV)
    f6 = SEED_DIR / "Справочник_лимитов_согласования_закупок_2026.csv"
    f6.write_text(
        """Категория_закупки,Сумма_до_руб,Кто_согласует,Срок_согласования,Система_заявок,Комментарий
Канцелярия и офисные нужды,25000,Руководитель АХО,1 рабочий день,Jira Service Desk,Без тендера
Подписки SaaS и облачные сервисы,100000,Руководитель отдела + ИТ-директор,2 рабочих дня,1С:Документооборот,Обязательна проверка ИБ по регламенту ИБ-07
Оборудование и ноутбуки,250000,ИТ-директор + Финансовый директор,3 рабочих дня,1С:Документооборот,Требуется 2 коммерческих предложения
Маркетинг и конференции,500000,Директор по маркетингу + Финдиректор,3 рабочих дня,1С:Документооборот,В рамках утверждённого квартального бюджета
Крупные контракты и подрядчики,5000000,Тендерный комитет + Генеральный директор,5 рабочих дней,1С:Документооборот,Обязателен тендер минимум от 3 поставщиков и проверка юротдела
""",
        encoding="utf-8",
    )
    files.append(f6)

    return files


def main():
    env = load_env()
    files = generate_seed_files()
    print(f"Generated {len(files)} seed documents in {SEED_DIR}")

    # Create temporary helper workflow in n8n to upload files into Google Drive via lVxTxuYMDhDaVQqN
    wh_path = "kf-temp-gdrive-uploader"
    helper_wf = {
        "name": "_TEMP_KF_GDrive_Seeder",
        "nodes": [
            {
                "id": str(uuid.uuid4()),
                "name": "Webhook",
                "type": "n8n-nodes-base.webhook",
                "typeVersion": 2,
                "webhookId": str(uuid.uuid4()),
                "position": [0, 0],
                "parameters": {
                    "httpMethod": "POST",
                    "path": wh_path,
                    "responseMode": "responseNode",
                    "options": {},
                },
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Upload To Google Drive",
                "type": "n8n-nodes-base.googleDrive",
                "typeVersion": 3,
                "position": [280, 0],
                "credentials": {
                    "googleDriveOAuth2Api": {
                        "id": "lVxTxuYMDhDaVQqN",
                        "name": "Google Drive account",
                    }
                },
                "parameters": {
                    "resource": "file",
                    "operation": "upload",
                    "inputDataFieldName": "file",
                    "name": "={{ $json.body.filename }}",
                    "driveId": {"__rl": True, "mode": "list", "value": "My Drive"},
                    "folderId": {"__rl": True, "mode": "id", "value": FOLDER_ID},
                    "options": {},
                },
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Respond",
                "type": "n8n-nodes-base.respondToWebhook",
                "typeVersion": 1.1,
                "position": [560, 0],
                "parameters": {
                    "respondWith": "json",
                    "responseBody": "={{ JSON.stringify({ id: $json.id, name: $json.name, mimeType: $json.mimeType, webViewLink: $json.webViewLink }) }}",
                    "options": {"responseCode": 200},
                },
            },
        ],
        "connections": {
            "Webhook": {"main": [[{"node": "Upload To Google Drive", "type": "main", "index": 0}]]},
            "Upload To Google Drive": {"main": [[{"node": "Respond", "type": "main", "index": 0}]]},
        },
        "settings": {"executionOrder": "v1"},
    }

    created = n8n_api(env, "POST", "/api/v1/workflows", helper_wf)
    wf_id = created["id"]
    print(f"Created temporary uploader workflow: {wf_id}")

    uploaded = []
    try:
        n8n_api(env, "POST", f"/api/v1/workflows/{wf_id}/activate")
        base = env["N8N_BASE_URL"].rstrip("/")
        url = f"{base}/webhook/{wh_path}"
        for fp in files:
            out = subprocess.check_output([
                "curl", "-sS", "-w", "\n%{http_code}", "-X", "POST", "--max-time", "60",
                "-F", f"file=@{fp}",
                "-F", f"filename={fp.name}",
                url,
            ], text=True)
            body, code = out.rsplit("\n", 1)
            print(f"  Upload [{code}] {fp.name} -> {body[:200]}")
            if int(code) == 200:
                uploaded.append(json.loads(body))
    finally:
        try:
            n8n_api(env, "DELETE", f"/api/v1/workflows/{wf_id}")
            print(f"Deleted temporary uploader workflow: {wf_id}")
        except Exception as e:
            print(f"Warning: failed to delete temp workflow {wf_id}: {e}", file=sys.stderr)

    print(f"\nUploaded {len(uploaded)}/{len(files)} files to Google Drive folder {FOLDER_ID}")


if __name__ == "__main__":
    main()
