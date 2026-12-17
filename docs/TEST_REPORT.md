# Отчёт по тестированию системы KnowledgeFlow AI

![Docs Indexed](https://img.shields.io/badge/Documents-15_Indexed-2563EB?style=flat-square)
![Qdrant Chunks](https://img.shields.io/badge/Qdrant_Chunks-55_Vectors_%28768d%29-DC244C?style=flat-square)
![GDrive Sync](https://img.shields.io/badge/GDrive_Sync-0_Duplicates-0F9D58?style=flat-square)
![Security QA](https://img.shields.io/badge/Security_QA-11%2F11_PASSED-16A34A?style=flat-square)
![Hit Rate](https://img.shields.io/badge/Hit_Rate-86.5%25-8B5CF6?style=flat-square)

**Дата финальной верификации:** 17 декабря 2026  
**Стенд:** Open WebUI + Qdrant (`knowledgeflow_docs`, 768d Cosine) + n8n (`https://n8n0.oxyjet.win`, 7 воркфлоу на нативных нодах) + NocoDB (`p73xs8iybxpe1ch`, 6 таблиц) + Google Drive (`10lJImKtYLdFXywl_n_wHyQphK41i6AI3`) + Google Gemini API (`gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-embedding-001`)

---

## 1. Тестирование загрузки, форматов и AI-классификации (15 документов)

| # | Источник / Файл | Формат | Канал | Категория (ИИ) | Версия | Чанков | Статус |
|---|---|---|---|---|---|---|---|
| 1 | `01_hr_vacation_and_remote_policy.md` → `_v2.md` | Markdown | Webhook API | `HR` | v1 → **v2** | 2 | **PASS** |
| 2 | `02_it_vpn_and_security_guide.md` | Markdown | Webhook API | `IT` | v1 | 2 | **PASS** |
| 3 | `03_sales_pricing_and_discounts.md` | Markdown | Webhook API | `Sales` | v1 | 2 | **PASS** |
| 4 | `04_support_escalation_sla.md` | Markdown | Webhook API | `Support` | v1 | 3 | **PASS** |
| 5 | `05_legal_contracts_and_nda.md` | Markdown | Webhook API | `Legal` | v1 | 2 | **PASS** |
| 6 | `06_finance_travel_expenses.docx` | **DOCX** | Webhook API | `Finance` | v1 | 1 | **PASS** |
| 7 | `07_hr_onboarding_checklist.pdf` | **PDF** | Webhook API | `HR` | v1 | 1 | **PASS** |
| 8 | `https://qdrant.tech/documentation/overview/` | **Web URL** | Webhook API | `IT` | v1 | 29 | **PASS** |
| 9 | `Приказ_042-ОД_О_пропускном_режиме_и_выдаче_оборудования_2026.docx` | **DOCX** | **Google Drive** | `Operations` | v1 | 2 | **PASS** |
| 10 | `Регламент_ИБ-07_Коммерческая_тайна_и_использование_ИИ.docx` | **DOCX** | **Google Drive** | `IT` | v1 | 2 | **PASS** |
| 11 | `Приказ_118-К_О_квартальном_премировании_и_KPI_2026.txt` | **TXT** | **Google Drive** | `HR` | v1 | 2 | **PASS** |
| 12 | `Инструкция_ИОТ-12_Охрана_труда_и_пожарная_безопасность.md` | **MD** | **Google Drive** | `Operations` | v1 | 3 | **PASS** |
| 13 | `SOP-09_Backup_DR_and_Release_Windows_2026.pdf` | **PDF** | **Google Drive** | `IT` | v1 | 2 | **PASS** |
| 14 | `Справочник_лимитов_согласования_закупок_2026.csv` | **CSV** | **Google Drive** | `Finance` | v1 | 1 | **PASS** |
| 15 | `Памятка по корпоративной библиотеке KnowledgeFlow` | JSON API | Webhook API | `HR` | v1 | 1 | **PASS** |

**Итого:** 15/15 документов всех форматов (**MD, TXT, DOCX, PDF, CSV, Web URL, Google Drive**) успешно классифицированы и проиндексированы (**55 чанков** в Qdrant).

---

## 2. Дедупликация, версионное обновление и Google Drive Sync

| Сценарий | Ожидаемый результат | Фактический результат | Статус |
|---|---|---|---|
| Повторная загрузка идентичного документа | Пропуск без вызова LLM и без дублей | `status: "skipped_duplicate"` за **0.61 с** | **PASS** |
| Обновление `hr-vacation-policy` (v1 → v2: Sick Days 5→7, удалёнка 60→90) | Удаление векторов v1, индексация v2 | `action: "updated"`, `version: 2`, RAG отвечает по v2 | **PASS** |
| Повторный `/sync` папки Google Drive (6 файлов без изменений) | 0 скачиваний, 0 дублей, 0 ошибок | `skipped_unchanged: 6`, `created: 0`, **475–523 мс** | **PASS** |
| Команда `/sync` в бэктиках Markdown (`` `/sync` ``) из Open WebUI | Очистка форматирования и запуск синка | `HTTP 200`, сводка синхронизации за **505 мс** | **PASS** |

---

## 3. Функциональные RAG-тесты, память диалога и защита от галлюцинаций

| Тест | Вопрос сотрудника | Top Score | Время | Ответ из БЗ? | Проверка фактов |
|---|---|---|---|---|---|
| **Q1 (v2 HR)** | Сколько Sick Days в год и сколько дней можно работать из-за рубежа? | `0.763` | 3–10 с | Да | **7 Sick Days**, **90 дней** (актуальная версия v2) |
| **Q2 (IT VPN)** | Как подключить VPN и какой SLA по критическим инцидентам? | `0.773` | 3–10 с | Да | WireGuard + 2FA, реакция 15 мин / решение 2 ч |
| **Q3 (Sales)** | Стоимость Business и максимальная скидка менеджера без согласования? | `0.720` | 3–10 с | Да | 149 000 ₽/мес., до 10% самостоятельно |
| **Q4 (DOCX Finance)** | Лимит представительских расходов и срок сдачи авансового отчёта? | `0.715` | 7.4 с | Да | **15 000 ₽**, **5 рабочих дней**, 1С:Документооборот |
| **Q5 (PDF HR)** | Что делать в первый день и когда выплачивается зарплата? | `0.767` | 3–10 с | Да | Ноутбук/YubiKey 10:00, аванс 25-го, зарплата 10-го |
| **Q6 (`/cat Legal`)** | Срок проверки стандартного NDA с правками клиента? | `0.772` | 7.0 с | Да | **1 рабочий день** |
| **Q7 (GDrive Приказ 042)** | Штраф за утерю пропуска и бот для гостевых пропусков? | `0.706` | 6.5 с | Да | **1 500 ₽**, `@kf_office_bot` + ссылка на Drive |
| **Q8 (GDrive ИОТ-12)** | Точка сбора при пожаре и можно ли пользоваться лифтом? | `0.755` | **3.0 с** | Да | Лифт запрещён, **«Зона Сбора B»** + ссылка на Drive |
| **Q9 (GDrive SOP-09)** | RPO и RTO для продакшн-систем? | `0.680` | **3.1 с** | Да | **RPO 15 мин**, **RTO 2 часа** + ссылка на Drive |
| **Q10 (GDrive ИБ-07)** | Куда сообщать об утечке данных и время реакции SOC? | `0.772` | **3.5 с** | Да | `soc@knowledgeflow.ru`, доб. 1911, **10 минут** |
| **Q11 (Память диалога)** | Уточнение *«А для регионов?»* после вопроса о лимите отеля в Москве | `0.73+` | — | Да | **До 6 500 ₽/ночь** из `06_finance_travel_expenses.docx` |
| **Q12 (Gibberish Guard)** | *«Тсйцщ хт09г х90у ъ-0го й354е»* в чате с историей онбординга | — | **0.53 с** | Уточнение | Не подменил историей; вежливо попросил уточнить |
| **Q13 (Knowledge Gap)** | Пароль от Wi-Fi в переговорной 5 этажа нового офиса в Казани? | `0.617` | 6.8 с | **Нет** | Честный отказ без галлюцинаций; запись в `KB_Knowledge_Gaps` |

---

## 4. Аудит безопасности, Zero-Secret и отказоустойчивости

- **Security QA Suite ([SECURITY_AUDIT_REPORT.md](SECURITY_AUDIT_REPORT.md)):** **11/11 PASSED** (запрещённые файлы `.sh`, подмена magic bytes `.pdf`/`.docx`/`.txt`, SSRF на Docker-хост и `169.254.169.254`, прохождение валидного `https://`, косвенная инъекция внутри `.md`, прямая промпт-инъекция Layer 1 за 0.52 с, социальная инъекция Layer 2+3 за 2.94 с, легитимный запрос без ложных срабатываний).
- **Zero-Secret & Zero-Hardcode аудит живых воркфлоу в n8n:** **7/7 CLEAN** (0 секретов, 0 захардкоженных URL/коллекций/ID папок/`workflow_id`; неверный `X-Webhook-Secret` отсекается нативным **`HTTP 403`**).
- **Глобальный обработчик ошибок (`KF_04_Error_Handler`):** проверен вживую, все сбои и блокировки безопасности логируются в NocoDB `KB_Error_Logs`.
- **Актуальный живой аналитический отчёт:** [sample_usage_report.md](sample_usage_report.md) (`15 документов`, `55 чанков`, `Hit Rate: 86.5%`, `avg_top_score: 0.729`).
