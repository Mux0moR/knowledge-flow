# KnowledgeFlow AI — Подробная техническая документация, архитектура и настройки

![n8n Native Nodes](https://img.shields.io/badge/n8n-Native_Nodes_%2B_12_Sticky_Notes-EA4B71?style=flat-square&logo=n8n&logoColor=white)
![Zero Hardcode](https://img.shields.io/badge/Config-Dynamic_KB__Config_%28Zero--Hardcode%29-0EA5E9?style=flat-square)
![Model Fallback](https://img.shields.io/badge/LLM_Fallback-3.5_%E2%86%92_3.1_Flash--Lite-4285F4?style=flat-square)
![Qdrant](https://img.shields.io/badge/Qdrant-Cosine_768d_%2B_6_Indexes-DC244C?style=flat-square)

## 1. Общая архитектура

Система корпоративной базы знаний **KnowledgeFlow** построена на микросервисной связке **Open WebUI + n8n + Qdrant + NocoDB + Google Drive + Google Gemini API** в общей изолированной Docker-сети `n8n-net`:

```mermaid
flowchart LR
    U["Сотрудник (Open WebUI / Web Form)"] -->|"Header Auth"| N8N["n8n (7 воркфлоу, Zero-Secret)"]
    GD["Google Drive (Приказы, регламенты)"] -->|"Native Google Drive v3"| N8N
    N8N -->|"AI Agent (Primary + Fallback)"| G_LLM["Gemini 3.5 / 3.1 Flash-Lite"]
    N8N -->|"Embeddings 768d / PDF OCR"| G_EMB["Gemini Embedding 001 + Vision"]
    N8N -->|"REST API (Vector Search + Delete by doc_id)"| QD["Qdrant (Rust, Cosine 768d)"]
    N8N -->|"Native NocoDB v3 (6 таблиц)"| NOCO["NocoDB (Base p73xs8iybxpe1ch)"]
```

### Компоненты и сетевая топология
| Компонент | Роль | Внутренний адрес (`n8n-net`) | Внешний доступ |
|---|---|---|---|
| **Open WebUI** | Веб-интерфейс чата, роли, история диалогов, Pipe Function | `http://knowledgeflow_open_webui:8080` | Cloudflare Tunnel (`https://...`) |
| **n8n** | Оркестрация загрузки, безопасности, RAG, Google Drive Sync, отчётов | `http://n8n:5678` | `https://n8n0.oxyjet.win` |
| **Qdrant** | Векторный поиск (Rust, Cosine `768d`, 6 keyword-индексов) | `http://knowledgeflow_qdrant:6333` | Закрыт во внутренней сети |
| **NocoDB** | Единый реестр документов, логи, пробелы, ошибки, `KB_Config` | `http://noco:8080` | `https://noco0.oxyjet.win` |
| **Google Gemini API** | Классификация, анализ запросов, RAG-генерация, эмбеддинги, OCR | `https://generativelanguage.googleapis.com/v1beta` | HTTPS (`googlePalmApi`) |

### Почему выделенный Qdrant вместо встроенной ChromaDB Open WebUI
Встроенная ChromaDB в Open WebUI работает в embedded-режиме внутри процесса контейнера и не предоставляет n8n полноценного API для управления жизненным циклом корпоративных документов. Выделенный **Qdrant** даёт:
- поиск за **10–15 мс** с фильтрацией по 6 keyword-индексам (`doc_id`, `category`, `department`, `doc_type`, `tags`, `status`);
- точечное удаление устаревших чанков по фильтру `doc_id` при обновлении версий `v1 → v2` и при удалении файла из Google Drive;
- точный косинусный `raw_score` для гибридного реранкинга и отсечения нерелевантных фрагментов;
- масштабирование до сотен тысяч документов без деградации памяти и скорости.

---

## 2. Используемые нейросети, эмбеддинги и алгоритмы

### Модели Google Gemini API
1. **`gemini-3.5-flash-lite`** (основная LLM-модель системы — скорость ответа ~2.6–4.0 с, низкая стоимость):
   - **Классификация и извлечение метаданных (`KF_01`):** строгая классификация по 9 категориям (`HR`, `IT`, `Sales`, `Legal`, `Finance`, `Operations`, `Product`, `Support`, `General`), определение отдела, типа документа (`instruction`, `policy`, `faq`, `article`, `report`, `contract`, `other`), генерация 4–7 тегов, резюме и реквизитов (номер/дата приказа, SLA, суммы, контакты).
   - **Query Analyzer (`KF_02`):** переформулирование уточняющих вопросов с учётом истории диалога, определение категории/тегов и семантическая проверка осмысленности (`is_meaningful`).
   - **RAG Answer (`KF_02`):** генерация персонализированных ответов в режиме `Cite-Before-Answer` (`grounded_quotes`).
   - **Мультимодальный OCR сканов PDF (`KF_01`):** дословное распознавание PDF без текстового слоя через `inlineData` (`temperature: 0.0`).
2. **`gemini-3.1-flash-lite`** (резервная LLM-модель):
   - Подключена через нативный механизм `needsFallback: true` в `AI Agent v3.1` для автоматического переключения при временных перегрузках (`503 High Demand`).
   - При одновременной недоступности обеих LLM включается **экстрактивный fallback** (вывод найденных документов из Qdrant вместо `HTTP 500`).
3. **`gemini-embedding-001`** (`outputDimensionality: 768`):
   - Индексация: `batchEmbedContents` с `taskType: "RETRIEVAL_DOCUMENT"` и префиксом метаданных документа.
   - Поиск: `embedContent` с `taskType: "RETRIEVAL_QUERY"`.

### Алгоритмы обработки, поиска и контроля качества
- **Извлечение текста:** нативный роутер форматов — PDF (`Extract From File: pdf` + авто-OCR сканов при `< 40` символов), DOCX (`Compression` + разбор `word/document.xml` с лимитом 2 МБ), TXT/MD/CSV (`Extract From File: text`), Google Docs/Sheets (нативный экспорт в `text/plain` и `text/csv`), Web URL (`HTTP Request` + очистка HTML).
- **Чанкинг:** абзацно-осознанное разбиение с перекрытием (`max_chunk_chars: 900` из `KB_Config`, overlap `150`) и сохранением дословного (verbatim) текста оригинала.
- **Дедупликация, версионность и архивация:**
  - Стабильный `doc_id` (для Google Drive — `gdrive-<file.id>`).
  - Двойная проверка: `modifiedTime <= indexed_at` (неизменённый файл даже не скачивается) + `SHA-256` контента (`skipped_duplicate`).
  - При изменении файла: инкремент `version`, удаление старых векторов в Qdrant по `doc_id`, запись новой версии (`updated`).
  - При удалении файла из папки Google Drive: удаление векторов из Qdrant, перевод строки в `KB_Documents` в `status = archived`, запись в `KB_Ingestion_Logs`.
- **Гибридный реранкинг и защита от галлюцинаций:**
  - Поиск `top-8` в Qdrant с обязательным фильтром `status = "active"` (и опциональным `/cat <Категория>`).
  - Мягкий буст `+0.03` за совпадение категории и `+0.015` за совпадение тега; порог отсечения `min_rag_score` (`0.45` из `KB_Config`).
  - **Cite-Before-Answer + верификация цитат:** модель обязана извлечь дословные `grounded_quotes`, которые программно сверяются по перекрытию слов (`>= 50%`) с реальными чанками Qdrant. При отсутствии подтверждённых цитат → `answered = false` и фиксация пробела в `KB_Knowledge_Gaps`.
- **Защита от нечитаемого ввода (Gibberish Guard):** детерминированный фильтр `isGibberishInput` + семантический флаг `is_meaningful` в `Query Analyzer` не дают подменять случайный набор символов старым вопросом из истории диалога.

---

## 3. Архитектура безопасности (Zero-Secret, Zero-Hardcode & Guardrails)

### Хранение секретов и конфигурации
Все секреты вынесены в 4 **n8n Credentials** (аудит живых воркфлоу: **7/7 CLEAN**):
1. `Google Gemini(PaLM) Api` (`6ofF9dxGHcCFZowx`) — LLM, эмбеддинги, OCR.
2. `NocoDB Token account` (`cXHs1hPiuFJcq7vx`) — нативные ноды NocoDB.
3. `Google Drive account` (`lVxTxuYMDhDaVQqN`) — нативные ноды Google Drive.
4. `KnowledgeFlow Webhook Auth` (`m4ZbhTUDyFvjXsi2`) — нативная авторизация `headerAuth` на всех Webhook-нодах (`HTTP 403` при неверном `X-Webhook-Secret`) и во всех внутренних межворкфлоу-вызовах.

Все параметры среды (`qdrant_url`, `qdrant_collection`, `n8n_internal_url`, `gdrive_folder_id`, `embedding_model`, `embedding_dim`, `min_rag_score`, `max_chunk_chars`) загружаются динамически из таблицы **`KB_Config`** в NocoDB.

### Матрица защитных барьеров
- **Загрузка файлов (`KF_01`):** allowlist расширений (`.pdf`, `.docx`, `.md`, `.txt`, `.csv`, `.html`), проверка magic bytes (`%PDF-`, `PK\x03\x04`, отсутствие null-байтов), лимит 15 МБ бинарных / 2 МБ текста / 2 МБ распакованного DOCX XML, санитизация имён файлов (`../`) и `doc_id` (против `where`-инъекций NocoDB), защита от CSV formula injection.
- **SSRF (`KF_01`):** чистый JS-валидатор URL — разрешены только публичные `http/https` домены; блокируются Docker-имена без точки, `localhost`, `*.local`, `*.internal`, `127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`, `::1`.
- **Indirect Prompt Injection (`KF_01`):** удаление невидимых bidi/zero-width символов, вырезание `<script>`/`<iframe>`, сканирование контента на директивы переопределения правил (`HTTP 400`, аудит в `KB_Error_Logs` и `KB_Ingestion_Logs`).
- **Direct Prompt Injection (`KF_02`):**
  - *Layer 1:* входной детектор + лимит 2 000 символов (блокировка за ~0.5 с без LLM + запись в `KB_Error_Logs`).
  - *Layer 2:* XML-изоляция `<untrusted_user_query>` / `<kb_document_data>` и строгая иерархия инструкций.
  - *Layer 3:* Output Leak Guardrail (блокировка утечек API-ключей, внутренних URL, системного промпта) + верификация `grounded_quotes`.

---

## 4. Состав воркфлоу в n8n и таблиц в NocoDB

### 7 активных воркфлоу (`workflows/*.json`)
Все воркфлоу оформлены цветными **Sticky Notes** (12 стикеров) и связаны с `KF_04_Error_Handler` через `errorWorkflow`:

| Воркфлоу | Назначение | Нативные ноды | Точка входа |
|---|---|---|---|
| [KF_00_Init_Qdrant.json](../workflows/KF_00_Init_Qdrant.json) | Создание коллекции и 6 keyword-индексов Qdrant | `Webhook (headerAuth)`, `NocoDB (KB_Config)`, `Sticky Note` | `POST /webhook/knowledgeflow-init` |
| [KF_01_Ingestion_Pipeline.json](../workflows/KF_01_Ingestion_Pipeline.json) | Охрана файлов/SSRF, парсинг + OCR, анти-инъекции, AI-классификация, Qdrant + NocoDB | `5× NocoDB`, `AI Agent + 2× Gemini`, `ExtractFromFile`, `Compression`, `3× Sticky` | `POST /webhook/knowledgeflow-ingest` |
| [KF_01b_Upload_Form.json](../workflows/KF_01b_Upload_Form.json) | Публичная веб-форма загрузки файлов и URL | `Form Trigger`, `NocoDB (KB_Config)`, `Sticky Note` | `https://n8n0.oxyjet.win/form/knowledgeflow-upload` |
| [KF_02_RAG_Chat_Assistant.json](../workflows/KF_02_RAG_Chat_Assistant.json) | RAG-чат, память, 3-уровневая защита, Gibberish Guard, `/sync`, NocoDB | `3× NocoDB`, `2× AI Agent + 3× Gemini`, `3× Sticky` | `POST /webhook/knowledgeflow-chat` |
| [KF_03_Analytics_Report.json](../workflows/KF_03_Analytics_Report.json) | Агрегация метрик по 5 таблицам NocoDB в Markdown-отчёт | `5× NocoDB (GetAll)`, `Sticky Note` | `POST /webhook/knowledgeflow-report` |
| [KF_04_Error_Handler.json](../workflows/KF_04_Error_Handler.json) | Централизованный перехват сбоев и классификация `severity` | `Error Trigger`, `NocoDB (Log Error)`, `Sticky Note` | `errorWorkflow` всех `KF_*` |
| [KF_05_GDrive_AutoSync.json](../workflows/KF_05_GDrive_AutoSync.json) | Автосинхронизация папки Google Drive + архивация удалённых | `Schedule (15 мин)`, `2× Google Drive v3`, `5× NocoDB`, `2× Sticky` | `POST /webhook/knowledgeflow-gdrive-sync` (`/sync`) |

### 6 таблиц в NocoDB (проект `p73xs8iybxpe1ch`)
1. **`KB_Documents`** (`m97apbsf2fqmrbv`) — единый реестр документов, метаданных, тегов, версий, `SHA-256` и статусов (`active` / `archived`).
2. **`KB_Query_Logs`** (`mclbpvq5i6zou60`) — журнал всех запросов, ответов, источников, `top_score`, `latency_ms` и модели.
3. **`KB_Knowledge_Gaps`** (`mbskn3bjgljw113`) — реестр пробелов знаний (вопросы без подтверждённого ответа в БЗ).
4. **`KB_Ingestion_Logs`** (`mepvorvsjb9nxzu`) — аудит загрузок (`created`, `updated`, `skipped_duplicate`, `archived`, `blocked_security`).
5. **`KB_Error_Logs`** (`mzf00ste7qgdas3`) — журнал технических сбоев и инцидентов безопасности (SSRF, поддельные файлы, промпт-инъекции).
6. **`KB_Config`** (`mms6z0d9lq8h8ru`) — динамическая таблица конфигурации всей системы (8 параметров, Zero-Hardcode).

---

## 5. Обоснование сочетания нативных нод и REST API (для ревью)

- **Нативные ноды** применены для всех бизнес-операций: **16 нод `NocoDB v3`**, **2 ноды `Google Drive v3`**, **8 AI-нод (`AI Agent v3.1` + `Google Gemini Chat Model v1` с `needsFallback`)**, `Extract From File`, `Compression`, `Form Trigger`, `Schedule Trigger`, `Error Trigger`.
- **`HTTP Request` (REST API)** осознанно оставлен ровно в 3 технических точках, где у встроенных нод есть ограничения:
  1. **Qdrant REST API:** создание коллекции и keyword-индексов, удаление устаревших чанков по фильтру `doc_id` при обновлении версий и архивации удалённых файлов, получение точного `raw_score` для гибридного реранкинга.
  2. **Gemini Embeddings (`batchEmbedContents` / `embedContent`):** указание компактной размерности `outputDimensionality: 768` из `KB_Config`.
  3. **Мультимодальный OCR сканов PDF:** передача PDF без текстового слоя в `gemini-3.5-flash-lite` через `inlineData`.

---

## 6. Расширяемость и опциональная интеграция с CRM / ERP

Для автоматического пополнения базы знаний из **Bitrix24, amoCRM, HubSpot, 1С или SAP** достаточно настроить исходящий webhook или воркфлоу в n8n, отправляющий `POST` на `https://n8n0.oxyjet.win/webhook/knowledgeflow-ingest` с заголовком `X-Webhook-Secret` и JSON `{ "doc_id": "crm-item-123", "title": "...", "text": "...", "source_type": "crm_sync" }`. Проверка безопасности, дедупликация, версионирование и AI-классификация сработают автоматически.
