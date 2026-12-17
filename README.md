# KnowledgeFlow AI — Корпоративная база знаний с ИИ

<p align="center">
  <a href="https://orcid.org/0009-0008-0186-4421"><img src="https://img.shields.io/badge/ORCID-0009--0008--0186--4421-A6CE39?style=for-the-badge&logo=orcid&logoColor=white" alt="ORCID" /></a>
  <a href="https://github.com/googyaipro"><img src="https://img.shields.io/badge/GitHub-Production-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Production" /></a>
  <a href="https://github.com/Mux0moR"><img src="https://img.shields.io/badge/GitHub-Engineering-24292F?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Engineering" /></a>
  <a href="https://www.upwork.com/freelancers/~01dbf198fe30cb068d"><img src="https://img.shields.io/badge/Upwork-Profile-14A800?style=for-the-badge&logo=upwork&logoColor=white" alt="Upwork" /></a>
  <a href="https://zenodo.org/doi/10.5281/zenodo.24833726"><img src="https://img.shields.io/badge/Zenodo_DOI-Universal_AI_Framework-024DAD?style=for-the-badge&logo=zenodo&logoColor=white" alt="Zenodo DOI" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/n8n-7_Workflows-EA4B71?style=for-the-badge&logo=n8n&logoColor=white" alt="n8n" />
  <img src="https://img.shields.io/badge/Open_WebUI-Pipe_Function-111827?style=for-the-badge&logo=openai&logoColor=white" alt="Open WebUI" />
  <img src="https://img.shields.io/badge/Qdrant-Vector_DB_768d-DC244C?style=for-the-badge&logo=rust&logoColor=white" alt="Qdrant" />
  <img src="https://img.shields.io/badge/NocoDB-6_Tables-3B82F6?style=for-the-badge&logo=airtable&logoColor=white" alt="NocoDB" />
  <img src="https://img.shields.io/badge/Google_Gemini-3.5_Flash--Lite-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Google Gemini" />
  <img src="https://img.shields.io/badge/Google_Drive-AutoSync-0F9D58?style=for-the-badge&logo=googledrive&logoColor=white" alt="Google Drive" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/Cloudflare-Tunnel-F38020?style=flat-square&logo=cloudflare&logoColor=white" alt="Cloudflare Tunnel" />
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Security_QA-11%2F11_PASSED-16A34A?style=flat-square&logo=shield&logoColor=white" alt="Security QA 11/11" />
  <img src="https://img.shields.io/badge/Zero--Secret_Audit-7%2F7_CLEAN-16A34A?style=flat-square&logo=letsencrypt&logoColor=white" alt="Zero-Secret Audit" />
  <img src="https://img.shields.io/badge/OWASP_Top_10_%2F_152--FZ-Aligned-0F766E?style=flat-square" alt="OWASP Top 10 / 152-FZ" />
  <img src="https://img.shields.io/badge/RAG_Latency-~2.6--4.0s-0EA5E9?style=flat-square" alt="RAG Latency" />
  <img src="https://img.shields.io/badge/Hit_Rate-86.5%25-8B5CF6?style=flat-square" alt="Hit Rate" />
</p>

> **Автор проекта:** **Ingvar O. Kraemer** *(Игорь Олегович Крамаренко)* — [ORCID 0009-0008-0186-4421](https://orcid.org/0009-0008-0186-4421)  
> **Профиль и сертификация:** *AI Systems Architect, Python Backend Developer & Certified Cybersecurity Specialist (660 ч., Skillbox SKB0331655)*  
> **Роль в проекте:** End-to-End проектирование архитектуры, сетевая изоляция и деплой, разработка zero-hallucination RAG-конвейера и воркфлоу автоматизации, AI Security / DevSecOps-аудит, автотестирование и документация.
>
> **Ключевые навыки и компетенции:**
> - **AI Systems Architecture & Zero-Hallucination RAG:** Qdrant (Cosine 768d, payload-индексы), гибридный реранкинг, *Cite-Before-Answer*, Google ADK, Google Gemini API (`gemini-3.5-flash-lite` / `3.1-flash-lite` / `embedding-001`), мультимодальный OCR и многоуровневый Fallback.
> - **Cybersecurity & DevSecOps:** сертифицированный специалист по ИБ (660 ч.), соответствие **OWASP Top 10 / 152-ФЗ**, 3-уровневая защита от прямых и косвенных Prompt Injection, SSRF / Magic-Bytes Guard, Header Auth, Gibberish Guard, Zero-Secret / Zero-Hardcode архитектура.
> - **Workflow & Agent Automation:** n8n (нативные ноды, централизованный Error Handler, Webhook API), MCP, автосинхронизация Google Drive без дублей, Open WebUI (custom Pipe Function).
> - **Python Backend & Infrastructure:** Python 3.12+ (`FastAPI`, `Django`, `asyncio`), PostgreSQL & database security, Docker Compose, изолированная сеть `n8n-net`, Cloudflare Tunnel, NocoDB.
> - **AI-Native Engineering Standards:** автор воспроизводимых стандартов AI-разработки — [Universal AI Development Framework (Zenodo DOI)](https://zenodo.org/doi/10.5281/zenodo.24833726).

Интеллектуальная система управления корпоративными знаниями (приказы, регламенты, инструкции, политики, справочники) для компании **KnowledgeFlow**. Объединяет удобный веб-чат **Open WebUI** для сотрудников, оркестрацию и автоматизацию в **n8n**, высокопроизводительный векторный поиск **Qdrant**, реестр и аналитику в **NocoDB**, автосинхронизацию с **Google Drive** и модели **Google Gemini API**.

---

## Соответствие бизнес-целям и болям заказчика

| Боль из ТЗ | Реализованное решение | Подтверждённый результат |
|---|---|---|
| Большие объёмы неструктурированных данных | Единый конвейер загрузки (`KF_01`) для **PDF (включая OCR сканов), DOCX, MD, TXT, CSV, HTML, Google Docs/Sheets и Web URL** | 15 документов / 55 векторных чанков по 7 категориям |
| Нет автоклассификации и метаданных | Нативный `AI Agent` + `Google Gemini 3.5 Flash-Lite` автоматически определяет категорию, отдел, тип, 4–7 тегов, резюме и ключевые реквизиты | 100% точность классификации в E2E-тестах |
| Долгий поиск актуальных ответов | Векторный поиск `Qdrant` (768d + 6 keyword-индексов) + гибридный реранкинг + память диалога + `Cite-Before-Answer` | **~2.6–4.0 с** на типовой текстовый RAG-запрос (поиск в Qdrant **10–15 мс**, `avg_top_score: 0.729`, **Hit Rate: 86.5%**) |
| Дублирование и устаревание знаний | Дедупликация по `doc_id` + `SHA-256`, версионная замена векторов `v1 → v2`, автоархивация файлов, удалённых из Google Drive (`KF_05`) | 0 дублей при повторном `/sync` (**475 мс**), удалённые приказы мгновенно исключаются из поиска |
| Нет адаптации и отчётности | Автофиксация неотвеченных вопросов в `KB_Knowledge_Gaps`, журнал всех запросов и загрузок, команда `/report` (`KF_03`) | Живой Markdown-отчёт прямо в чате Open WebUI и таблицы в NocoDB |

---

## Архитектура системы

Все сервисы взаимодействуют внутри изолированной Docker-сети `n8n-net` без лишних сетевых хопов; внешний доступ для сотрудников и администраторов организован через **Cloudflare Tunnel**.

```mermaid
flowchart TB
    subgraph Users["Интерфейсы пользователей"]
        OWUI["Open WebUI (Чат сотрудников, роли, история, /cat, /report, /sync)"]
        FORM["n8n Web Form (Загрузка PDF/DOCX/MD/TXT/URL)"]
        GDRIVE["Google Drive (Папка приказов и регламентов)"]
    end

    subgraph N8N["n8n — Оркестратор (7 воркфлоу, Zero-Secret / Zero-Hardcode)"]
        KF05["KF_05_GDrive_AutoSync\n(Schedule 15 мин + /sync)"]
        KF01B["KF_01b_Upload_Form"]
        KF01["KF_01_Ingestion_Pipeline\n(File/SSRF Guard -> OCR -> Indirect Inj Scan -> AI Classify -> Qdrant)"]
        KF02["KF_02_RAG_Chat_Assistant\n(Prompt Guard -> Gibberish Guard -> Query Analyzer -> Qdrant -> RAG Agent)"]
        KF03["KF_03_Analytics_Report\n(Отчёт из 5 таблиц NocoDB)"]
        KF04["KF_04_Error_Handler\n(Глобальный Error Trigger)"]
        KF00["KF_00_Init_Qdrant\n(Коллекция + 6 индексов)"]
    end

    subgraph Storage["Хранилища и ИИ"]
        QDRANT["Qdrant (Rust, Cosine 768d, 6 keyword-индексов)"]
        NOCODB["NocoDB (6 таблиц: Documents, Query_Logs, Gaps, Ingestion, Errors, Config)"]
        GEMINI["Google Gemini API\n(3.5-flash-lite + Fallback 3.1-flash-lite + embedding-001)"]
    end

    OWUI -->|"Pipe Function (Header Auth)"| KF02
    OWUI -->|"/report"| KF03
    OWUI -->|"/sync"| KF05
    FORM --> KF01B --> KF01
    GDRIVE -->|"Native Google Drive v3"| KF05 --> KF01
    KF01 & KF02 & KF05 <--> QDRANT
    KF00 --> QDRANT
    KF01 & KF02 & KF03 & KF04 & KF05 <-->|"Native NocoDB v3"| NOCODB
    KF01 & KF02 <-->|"Native AI Agent + Embeddings/OCR"| GEMINI
```

### Почему выбраны именно Open WebUI и Qdrant

- **Open WebUI (через кастомный [knowledgeflow_pipe.py](open_webui/knowledgeflow_pipe.py)):**
  - Готовый корпоративный веб-интерфейс с авторизацией, ролями, историей чатов, мобильной адаптацией и статус-индикаторами.
  - Передаёт профиль сотрудника (`user_name`, `user_email`, `user_role`) и контекст последних сообщений (`HISTORY_MESSAGES = 6`) для персонализированных ответов и понимания уточняющих вопросов (*«А для регионов?»*).
  - Поддерживает кликабельные ссылки на оригиналы документов в Google Drive и встроенные команды `/cat`, `/report`, `/sync`, `/help`.
- **Выделенный Qdrant вместо встроенной ChromaDB Open WebUI:**
  - Встроенная ChromaDB в Open WebUI работает в embedded-режиме внутри Python-процесса контейнера и не даёт n8n внешнего API для управления версиями и фильтрами.
  - **Qdrant** (написан на Rust) обеспечивает поиск за **10–15 мс**, нативные keyword payload-индексы (`doc_id`, `category`, `department`, `doc_type`, `tags`, `status`), точечное удаление устаревших векторов по фильтру `doc_id` и масштабирование до сотен тысяч документов без деградации скорости.

---

## Информационная безопасность (Defense in Depth)

Безопасность встроена на каждом этапе — от сетевого контура и хранения секретов до загрузки файлов и генерации ответов. Полные результаты 11/11 автотестов зафиксированы в [docs/SECURITY_AUDIT_REPORT.md](docs/SECURITY_AUDIT_REPORT.md).

### 1. Zero-Secret & Zero-Hardcode (Аудит 7/7 CLEAN)
- **Ни одного секрета в воркфлоу:** все ключи и токены хранятся исключительно в **n8n Credentials**:
  - `Google Gemini(PaLM) Api` (`googlePalmApi`)
  - `NocoDB Token account` (`nocoDbApiToken`)
  - `Google Drive account` (`googleDriveOAuth2Api`)
  - `KnowledgeFlow Webhook Auth` (`httpHeaderAuth` — встроенная авторизация **`headerAuth`** на всех Webhook-нодах, отклоняющая неавторизованные запросы с **`HTTP 403`** ещё до запуска первой ноды).
- **Ни одного захардкоженного URL, ID или порога:** все runtime-параметры (`qdrant_url`, `qdrant_collection`, `n8n_internal_url`, `gdrive_folder_id`, `embedding_model`, `embedding_dim`, `min_rag_score`, `max_chunk_chars`) загружаются динамически из таблицы **`KB_Config`** в NocoDB.
- **Динамический аудит:** во всех записях логов используются встроенные выражения `$workflow.id` и `$workflow.name`.

### 2. Защита конвейера загрузки файлов (`KF_01_Ingestion_Pipeline`)
- **Allowlist расширений:** разрешены только `.pdf`, `.docx`, `.md`, `.txt`, `.csv`, `.html`. Исполняемые и скриптовые файлы (`.sh`, `.exe`, `.js`, `.svg` и т.д.) отклоняются с `HTTP 400`.
- **Проверка сигнатур (Magic Bytes):**
  - `.pdf` обязан начинаться с `%PDF-`,
  - `.docx` обязан иметь ZIP-заголовок `PK\x03\x04` и распакованный `word/document.xml` ≤ **2 МБ** (защита от ZIP/XML-бомб),
  - текстовые файлы проверяются на отсутствие нулевых байтов (`0x00`) против маскировки бинарников.
- **Защита от SSRF (`source_url`):** разрешены только публичные `http/https` домены; блокируются однословные Docker-имена (`n8n`, `noco`, `knowledgeflow_qdrant`, `pg`), `localhost`, `*.local`, `*.internal`, loopback (`127.0.0.0/8`, `::1`), RFC1918 (`10/8`, `172.16/12`, `192.168/16`) и cloud metadata (`169.254.169.254`).
- **Защита от Indirect Prompt Injection в документах:** очистка скрытых zero-width/bidi Unicode-символов, удаление `<script>`/`<iframe>`, сканирование текста на директивы перехвата управления — заражённые документы отклоняются (`HTTP 400`), не попадают в Qdrant и фиксируются в `KB_Error_Logs` и `KB_Ingestion_Logs` (`blocked_security`).
- **Санитизация метаданных:** защита от path traversal (`../`), инъекций в `where`-фильтр NocoDB и CSV/Excel formula injection.

### 3. Трёхуровневая защита RAG-чата (`KF_02_RAG_Chat_Assistant`)
- **Layer 1 (Input Guardrail):** детектор прямых промпт-инъекций и лимит длины 2 000 символов — блокирует атаки за **~0.5 с** без вызова LLM и логирует инцидент в `KB_Error_Logs`.
- **Layer 2 (Структурная XML-изоляция):** пользовательский ввод и фрагменты документов изолированы в `<untrusted_user_query>` и `<kb_document_data>` с жёсткой иерархией инструкций.
- **Layer 3 (Cite-Before-Answer + Output Leak Guardrail):** модель обязана привести дословные цитаты `grounded_quotes`, которые программно сверяются с реальными чанками Qdrant; выходной фильтр дополнительно блокирует любые утечки ключей, внутренних URL и системного промпта.
- **Защита от нечитаемого ввода (Gibberish Guard):** двухуровневый фильтр (`isGibberishInput` + семантический флаг `is_meaningful`) предотвращает подмену бессмысленного ввода (`Тсйцщ хт09г...`) предыдущим вопросом из истории диалога.

---

## Масштабируемость, отказоустойчивость и понятность

### Производительность и масштабирование
- **Компактные эмбеддинги `768d` (`gemini-embedding-001`):** в 4 раза меньше RAM и в 4 раза быстрее поиск, чем `3072d`, при сохранении высокой точности (`avg_top_score: 0.729`).
- **Типичное время ответа (текстовый RAG):** **~2.6–4.0 с** (Query Analyzer ~0.8 с + Embedding ~0.4 с + Qdrant ~0.015 с + RAG Answer ~1.3 с + NocoDB ~0.04 с; в агрегированном [sample_usage_report.md](docs/sample_usage_report.md) среднее выше из-за тяжёлых тестовых прогонов, fallback-проверок и многостраничного контекста).
- **Батч-троттлинг Google Drive (`KF_05`):** пакетная отправка файлов с паузой 400 мс и авто-ретраями (3 попытки) на Gemini-нодах защищает от rate-limit при загрузке десятков документов.
- **Горизонтальная готовность:** Qdrant, Open WebUI, n8n и NocoDB полностью контейнеризованы и разделены по ролям; параметры чанкинга и порогов релевантности регулируются без редеплоя через `KB_Config`.

### Отказоустойчивость
- **Встроенный Model Fallback:** нативные ноды `AI Agent v3.1` настроены с `needsFallback: true` — при временной перегрузке `gemini-3.5-flash-lite` автоматически подключается `gemini-3.1-flash-lite`, а при полной недоступности облачного API срабатывает экстрактивный fallback (возврат найденных документов из Qdrant).
- **Централизованный `KF_04_Error_Handler`:** подключён как `errorWorkflow` ко всем 6 рабочим воркфлоу, классифицирует ошибки (`critical` / `warning` / `error`) и сохраняет контекст сбоя в `KB_Error_Logs`.

### Понятность для команды и проверяющего
- **Максимум нативных нод n8n:** 16 нативных нод `NocoDB v3`, 2 нативные ноды `Google Drive v3`, 8 нативных AI-нод (`AI Agent v3.1` + `Google Gemini Chat Model v1`), `Extract From File`, `Compression`, `Form Trigger`, `Schedule Trigger`, `Error Trigger`.
- **12 цветных Sticky Notes** на канвасах всех 7 воркфлоу подробно объясняют назначение каждого блока и обоснование точечного использования REST API (удаление векторов по `doc_id`, payload-индексы, `768d`, OCR сканов PDF).

---

## Структура репозитория

```text
knowledge-flow/
├── README.md                              # Главная презентация и описание проекта
├── docker-compose.yml                     # Docker-стек Open WebUI + Qdrant (подключение к сети n8n-net)
├── .env.example                           # Шаблон переменных окружения (без секретов)
├── open_webui/
│   └── knowledgeflow_pipe.py              # Pipe Function для Open WebUI (чат, /cat, /report, /sync, /help)
├── workflows/                             # Чистые JSON-экспорты всех 7 воркфлоу (0 секретов, 0 хардкода)
│   ├── KF_00_Init_Qdrant.json             # Создание коллекции и 6 keyword-индексов в Qdrant
│   ├── KF_01_Ingestion_Pipeline.json      # Загрузка, охрана файлов/SSRF, OCR, AI-классификация, Qdrant + NocoDB
│   ├── KF_01b_Upload_Form.json            # Публичная веб-форма загрузки файлов и URL
│   ├── KF_02_RAG_Chat_Assistant.json      # RAG-поиск, 3-уровневая защита, память диалога, Cite-Before-Answer
│   ├── KF_03_Analytics_Report.json        # Генератор сводного отчёта из 5 таблиц NocoDB
│   ├── KF_04_Error_Handler.json           # Централизованный обработчик ошибок (Error Trigger -> KB_Error_Logs)
│   └── KF_05_GDrive_AutoSync.json         # Автосинхронизация Google Drive (15 мин + /sync, архивация удалённых)
├── scripts/
│   ├── setup_nocodb.py                    # Идемпотентное создание 6 таблиц NocoDB + сидинг KB_Config
│   ├── deploy_n8n.py                      # Сборка, экспорт, деплой и активация всех 7 воркфлоу через n8n API
│   ├── setup_qdrant.py                    # Альтернативный локальный инициализатор коллекции Qdrant
│   ├── seed_gdrive.py                     # Генератор и загрузчик 6 тестовых приказов/регламентов в Google Drive
│   ├── run_e2e_tests.py                   # Комплексные E2E-тесты (MD, DOCX, PDF, URL, дубли, v2, RAG, отчёт)
│   └── run_security_qa.py                 # 11 автоматических тестов информационной безопасности
├── sample_docs/                           # Демонстрационная корпоративная база знаний (14 документов)
└── docs/
    ├── ARCHITECTURE_AND_SETUP.md          # Подробная техническая документация, модели, алгоритмы и настройки
    ├── USER_AND_ADMIN_GUIDE.md            # Руководство сотрудника (Open WebUI) и администратора (NocoDB/Drive)
    ├── TEST_REPORT.md                     # Результаты функционального и интеграционного тестирования
    ├── SECURITY_AUDIT_REPORT.md           # Отчёт по проверке безопасности (11/11 PASS + Zero-Secret 7/7 CLEAN)
    ├── sample_usage_report.md             # Пример живого аналитического отчёта по использованию БЗ
    └── DEMO_AND_SUBMISSION_CHECKLIST.md   # Сценарий видео-демо и чек-лист сдачи по всем 5 пунктам ТЗ
```

---

## Быстрое развёртывание

1. **Подготовьте `.env`:** скопируйте [.env.example](.env.example) в `.env` и заполните ключи/URL (`N8N_BASE_URL`, `N8N_API_KEY`, `NOCODB_URL`, `NOCODB_BASE_ID`, `NOCODB_API_TOKEN`, `GEMINI_API_KEY`, `N8N_WEBHOOK_SECRET`).
2. **Поднимите Open WebUI и Qdrant в общей сети с n8n (`n8n-net`):**
   ```bash
   docker compose up -d
   ```
3. **Создайте 6 таблиц и `KB_Config` в NocoDB:**
   ```bash
   python3 scripts/setup_nocodb.py
   ```
4. **Разверните и активируйте все 7 воркфлоу в n8n:**
   ```bash
   python3 scripts/deploy_n8n.py
   ```
5. **Инициализируйте коллекцию Qdrant (1 раз):**
   ```bash
   curl -X POST -H "X-Webhook-Secret: $N8N_WEBHOOK_SECRET" "$N8N_BASE_URL/webhook/knowledgeflow-init"
   ```
6. **Подключите Pipe Function в Open WebUI:**
   - *Admin Panel → Functions → `+ New Function`* → вставьте код [open_webui/knowledgeflow_pipe.py](open_webui/knowledgeflow_pipe.py) → включите **Enabled** → в **Valves** укажите `WEBHOOK_SECRET`.
7. **Запустите проверки качества и безопасности:**
   ```bash
   python3 scripts/run_e2e_tests.py
   python3 scripts/run_security_qa.py
   ```

---

## Документация для сдачи (соответствие ТЗ)

1. **Рабочая ссылка на систему:** Open WebUI (через Cloudflare Tunnel) + форма загрузки `https://n8n0.oxyjet.win/form/knowledgeflow-upload`.
2. **Документация и настройки всех этапов:** [docs/ARCHITECTURE_AND_SETUP.md](docs/ARCHITECTURE_AND_SETUP.md), [docs/USER_AND_ADMIN_GUIDE.md](docs/USER_AND_ADMIN_GUIDE.md) и канвасы со Sticky Notes в `workflows/`.
3. **Результаты тестирования на реальных примерах:** [docs/TEST_REPORT.md](docs/TEST_REPORT.md) и [docs/SECURITY_AUDIT_REPORT.md](docs/SECURITY_AUDIT_REPORT.md).
4. **Пример отчётов по использованию БЗ:** [docs/sample_usage_report.md](docs/sample_usage_report.md) (плюс живая команда `/report` в чате Open WebUI).
5. **Сценарий демонстрации и чек-лист приёмки:** [docs/DEMO_AND_SUBMISSION_CHECKLIST.md](docs/DEMO_AND_SUBMISSION_CHECKLIST.md).
