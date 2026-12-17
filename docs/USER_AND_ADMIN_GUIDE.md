# Руководство пользователя и администратора KnowledgeFlow AI

![Open WebUI](https://img.shields.io/badge/Open_WebUI-Chat_Commands-111827?style=flat-square&logo=openai&logoColor=white)
![Google Drive](https://img.shields.io/badge/Google_Drive-AutoSync_15m-0F9D58?style=flat-square&logo=googledrive&logoColor=white)
![NocoDB](https://img.shields.io/badge/NocoDB-Admin_%26_Analytics-3B82F6?style=flat-square&logo=airtable&logoColor=white)
![Anti-Hallucination](https://img.shields.io/badge/RAG-Cite--Before--Answer-8B5CF6?style=flat-square)

## Часть 1. Руководство сотрудника (Open WebUI)

### Начало работы
1. Откройте корпоративный портал **Open WebUI** по выданной ссылке и войдите под своей учётной записью.
2. В списке моделей сверху выберите **KnowledgeFlow AI (База знаний)**.
3. Задавайте вопросы естественным русским языком — ассистент автоматически найдёт нужные приказы, регламенты и инструкции и даст структурированный ответ со ссылками на источники.

### Поддерживаемые команды в чате
| Команда | Что делает | Пример |
|---|---|---|
| *Обычный вопрос* | Семантический поиск по всей базе знаний с автоопределением категории и ссылками на оригиналы | *«Какой лимит на отель в командировке и за сколько дней сдать отчёт?»* |
| *Уточнение в том же чате* | Память диалога (последние 6 сообщений) подхватывает контекст предыдущего вопроса | *«А для регионов?»* |
| `/cat <Категория> <вопрос>` | Принудительный фильтр по категории (`HR`, `IT`, `Sales`, `Legal`, `Finance`, `Operations`, `Product`, `Support`) | `/cat Legal Сколько дней проверяют стандартный NDA?` |
| `/report` или `/отчет` | Формирует живой сводный отчёт по использованию БЗ (документы, Hit Rate, скорость, обновления, пробелы, инциденты) | `/report` |
| `/sync` (или `/sync force`) | Мгновенная синхронизация папки Google Drive с базой знаний (новые, обновлённые и удалённые файлы) | `/sync` |
| `/help` или `/помощь` | Показывает список команд и ссылку на форму загрузки документов | `/help` |

### Как работают ответы и защита от галлюцинаций
- Каждый ответ формируется **строго по документам из базы знаний** (режим *Cite-Before-Answer*).
- Под ответом выводится блок **«Источники из базы знаний»** с категорией, коэффициентом релевантности и кликабельной ссылкой на оригинал документа в Google Drive.
- Если в базе знаний нет подтверждённой информации по вашему вопросу, бот честно сообщит об этом и **автоматически запишет запрос в реестр пробелов (`KB_Knowledge_Gaps`)**, чтобы профильный отдел добавил нужную статью.
- Если случайно отправить бессмысленный набор символов, бот не будет выдумывать ответ, а вежливо попросит переформулировать вопрос.

### Как загрузить новый документ в базу знаний
- **Способ 1 (Веб-форма):** перейдите на `https://n8n0.oxyjet.win/form/knowledgeflow-upload`, прикрепите файл (**PDF, DOCX, MD, TXT, CSV, HTML**) или вставьте публичный HTTPS-URL статьи и нажмите «Отправить».
- **Способ 2 (Google Drive):** просто положите приказ, инструкцию или Google Doc/Sheet в корпоративную папку Google Drive — документ автоматически проиндексируется в течение 15 минут (или мгновенно по команде `/sync`).

---

## Часть 2. Руководство администратора (NocoDB, Google Drive, Open WebUI, n8n)

### 1. Управление настройками без правки воркфлоу (`KB_Config` в NocoDB)
Откройте проект **Knowledge Flow** (`p73xs8iybxpe1ch`) в NocoDB (`https://noco0.oxyjet.win`) → таблица **`KB_Config`**:

| Параметр (`key`) | Значение по умолчанию | Назначение |
|---|---|---|
| `qdrant_url` | `http://knowledgeflow_qdrant:6333` | Адрес Qdrant в Docker-сети |
| `qdrant_collection` | `knowledgeflow_docs` | Имя коллекции векторов |
| `n8n_internal_url` | `http://n8n:5678` | Внутренний адрес n8n |
| `gdrive_folder_id` | `10lJImKtYLdFXywl_n_wHyQphK41i6AI3` | ID отслеживаемой папки Google Drive |
| `embedding_model` | `gemini-embedding-001` | Модель эмбеддингов |
| `embedding_dim` | `768` | Размерность векторов |
| `min_rag_score` | `0.45` | Порог релевантности Qdrant (увеличьте до `0.55` для ещё более строгого отбора) |
| `max_chunk_chars` | `900` | Размер текстового чанка при индексации |

Изменения вступают в силу **со следующего запроса** без перезапуска контейнеров и без редактирования воркфлоу.

### 2. Жизненный цикл документов в Google Drive
- **Добавление нового приказа:** положите файл в папку Drive → при следующем `/sync` (или через 15 мин) он получит `doc_id = gdrive-<file.id>`, AI-теги и векторы в Qdrant.
- **Обновление редакции документа:** отредактируйте Google Doc или загрузите новую версию того же файла в Drive → старые векторы автоматически удалятся, запишется `version + 1`.
- **Отмена устаревшего приказа:** удалите файл из папки Google Drive (или переместите в архивную папку вне корня) → при следующем `/sync` его векторы **удаляются из Qdrant**, а статус в `KB_Documents` меняется на `archived`.

### 3. Регулярная работа с аналитикой и инцидентами в NocoDB
- **`KB_Knowledge_Gaps`:** просматривайте строки со статусом `new` — это реальные вопросы сотрудников, на которые в базе знаний нет статей. После добавления документа поменяйте статус строки на `resolved`.
- **`KB_Error_Logs`:** контролируйте технические сбои (`KF_04_Error_Handler`) и попытки атак (`Security Guardrail: File/SSRF Check`, `Indirect Prompt Injection`, `Direct Prompt Injection`).
- **`KB_Documents` и `KB_Ingestion_Logs`:** аудит всех загрузок, версий, пропущенных дублей и заблокированных файлов.

### 4. Настройка Pipe Function в Open WebUI (Valves)
В Open WebUI: *Admin Panel → Functions → KnowledgeFlow AI → шестерёнка (Valves)*:
- `N8N_CHAT_WEBHOOK_URL`: `http://n8n:5678/webhook/knowledgeflow-chat`
- `N8N_REPORT_WEBHOOK_URL`: `http://n8n:5678/webhook/knowledgeflow-report`
- `N8N_GDRIVE_SYNC_WEBHOOK_URL`: `http://n8n:5678/webhook/knowledgeflow-gdrive-sync`
- `N8N_UPLOAD_FORM_URL`: `https://n8n0.oxyjet.win/form/knowledgeflow-upload`
- `WEBHOOK_SECRET`: секрет из credential `KnowledgeFlow Webhook Auth`
- `HISTORY_MESSAGES`: глубина памяти диалога (по умолчанию `6`).
