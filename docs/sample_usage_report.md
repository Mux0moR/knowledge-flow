## 📊 Отчёт по использованию базы знаний KnowledgeFlow
*Сформирован: 2026-12-17 15:11:12 UTC*

### 1. Состояние базы знаний
- **Всего активных документов:** 15 (всего в реестре: 15)
- **Векторных чанков в Qdrant:** 55
- **По категориям:** HR (4), IT (4), Finance (2), Operations (2), Sales (1), Support (1), Legal (1)
- **По типам:** instruction (9), policy (5), article (1)

### 2. Статистика запросов и качества поиска
- **Всего запросов сотрудников:** 37
- **Успешных ответов из БЗ (Hit Rate):** 32/37 (**86.5%**)
- **Средняя релевантность (Top Score):** 0.729
- **Скорость обработки:** средняя **12872 мс** (P95: 71685 мс)
- **Популярные категории запросов:** HR (13), IT (8), Operations (8), Legal (3), General (2)

### 3. Обновления и дедупликация
- **Всего операций индексации:** 33
- **Разбивка:** created: 15 | skipped_duplicate: 12 | blocked_security: 5 | updated: 1

### 4. Пробелы в знаниях (актуальные запросы вне БЗ; тестовые ИБ-прогоны и служебные команды отфильтрованы): 1
- **[IT]** «Какой пароль от гостевого Wi-Fi в переговорной на 5 этаже нового офиса в Казани?» *(score: 0.6169, guest@knowledgeflow.ru)*

### 5. Мониторинг ошибок и безопасности (KF_04_Error_Handler)
- **Всего событий:** 42 (открытых: 42)
- **[warning]** `KF_02_RAG_Chat_Assistant` → `Security Guardrail: Direct Prompt Injection`: Обнаружена попытка промпт-инъекции (правила: override_instructions_ru, system_prompt_leak_ru)
- **[critical]** `KF_01_Ingestion_Pipeline` → `Security Guardrail: Indirect Prompt Injection`: Обнаружена косвенная промпт-инъекция в содержимом документа (правила: override_instructions_ru, jailbreak_role_switch, i
- **[critical]** `KF_01_Ingestion_Pipeline` → `Security Guardrail: File/SSRF Check`: SSRF-блокировка: запрещён доступ к внутреннему/локальному хосту "169.254.169.254"
- **[critical]** `KF_01_Ingestion_Pipeline` → `Security Guardrail: File/SSRF Check`: SSRF-блокировка: запрещён доступ к внутреннему/локальному хосту "knowledgeflow_qdrant"
- **[critical]** `KF_01_Ingestion_Pipeline` → `Security Guardrail: File/SSRF Check`: Обнаружены бинарные нулевые байты в текстовом файле (подозрение на подмену расширения)
