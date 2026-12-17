"""
title: KnowledgeFlow AI Assistant (n8n RAG + Gemini + Qdrant + NocoDB)
author: KnowledgeFlow
version: 1.0.0
description: Connects Open WebUI chat directly to n8n KnowledgeFlow RAG & Analytics workflows.
requirements: requests
"""

import asyncio
import re
import time
from typing import Any, Awaitable, Callable, Dict, List, Optional, Union

import requests
from pydantic import BaseModel, Field


class Pipe:
    class Valves(BaseModel):
        N8N_CHAT_WEBHOOK_URL: str = Field(
            default="http://n8n:5678/webhook/knowledgeflow-chat",
            description="Webhook URL for the n8n RAG Chat workflow (internal n8n-net or public https://n8n0.oxyjet.win/webhook/knowledgeflow-chat)",
        )
        N8N_REPORT_WEBHOOK_URL: str = Field(
            default="http://n8n:5678/webhook/knowledgeflow-report",
            description="Webhook URL for the n8n Analytics Report workflow",
        )
        N8N_GDRIVE_SYNC_WEBHOOK_URL: str = Field(
            default="http://n8n:5678/webhook/knowledgeflow-gdrive-sync",
            description="Webhook URL for the n8n Google Drive AutoSync workflow",
        )
        N8N_UPLOAD_FORM_URL: str = Field(
            default="https://n8n0.oxyjet.win/form/knowledgeflow-upload",
            description="Public Form URL for uploading new documents into KnowledgeFlow",
        )
        WEBHOOK_SECRET: str = Field(
            default="",
            description="Shared secret sent in X-Webhook-Secret header (configure in Open WebUI Valves to match KnowledgeFlow Webhook Auth credential in n8n)",
        )
        REQUEST_TIMEOUT_SEC: int = Field(
            default=90,
            description="Timeout for n8n webhook calls in seconds",
        )
        HISTORY_MESSAGES: int = Field(
            default=6,
            description="Number of recent chat messages forwarded to n8n for context",
        )

    def __init__(self):
        self.valves = self.Valves()

    def pipes(self) -> List[Dict[str, str]]:
        return [
            {
                "id": "knowledgeflow-rag",
                "name": "KnowledgeFlow AI (База знаний)",
            }
        ]

    async def _emit_status(
        self,
        __event_emitter__: Optional[Callable[[dict], Awaitable[None]]],
        description: str,
        done: bool = False,
    ) -> None:
        if __event_emitter__:
            await __event_emitter__(
                {
                    "type": "status",
                    "data": {"description": description, "done": done},
                }
            )

    def _headers(self) -> Dict[str, str]:
        return {
            "Content-Type": "application/json",
            "X-Webhook-Secret": self.valves.WEBHOOK_SECRET,
            "User-Agent": "OpenWebUI-KnowledgeFlow-Pipe/1.0",
        }

    def _post_sync(self, url: str, payload: Dict[str, Any], timeout: int) -> Dict[str, Any]:
        resp = requests.post(
            url,
            headers=self._headers(),
            json=payload,
            timeout=timeout,
        )
        resp.raise_for_status()
        return resp.json()

    async def _post_webhook(self, url: str, payload: Dict[str, Any], timeout: int) -> Dict[str, Any]:
        return await asyncio.to_thread(self._post_sync, url, payload, timeout)

    async def pipe(
        self,
        body: Dict[str, Any],
        __user__: Optional[Dict[str, Any]] = None,
        __metadata__: Optional[Dict[str, Any]] = None,
        __event_emitter__: Optional[Callable[[dict], Awaitable[None]]] = None,
    ) -> Union[str, Dict[str, Any]]:
        messages = body.get("messages", [])
        if not messages:
            return "Задайте вопрос по базе знаний KnowledgeFlow."

        last_msg = messages[-1].get("content", "")
        if isinstance(last_msg, list):
            # Handle multimodal content blocks from Open WebUI
            text_parts = [p.get("text", "") for p in last_msg if isinstance(p, dict) and p.get("type") == "text"]
            question = "\n".join(text_parts).strip()
        else:
            question = str(last_msg).strip()

        if not question:
            return "Пожалуйста, введите текстовый вопрос."

        # Handle Open WebUI background system tasks (title/tags/follow-up generation)
        # without polluting n8n RAG analytics or KB_Knowledge_Gaps.
        if question.startswith("### Task:"):
            if '"title"' in question:
                return '{"title": "KnowledgeFlow AI"}'
            if '"tags"' in question:
                return '{"tags": ["KnowledgeFlow", "База знаний"]}'
            if '"follow_ups"' in question or "Predict 3-5" in question:
                return '{"follow_ups": ["/report", "Какие ещё регламенты есть в базе знаний?"]}'
            return "{}"

        clean_cmd = re.sub(r"[`*_~'\"]+", "", question).strip().lower()

        # Utility command: /help
        if clean_cmd in ("/help", "/помощь"):
            return (
                "### KnowledgeFlow AI — команды\n"
                "- **Обычный вопрос** — семантический поиск по базе знаний с авто-определением категории и цитатами.\n"
                "- `/cat <Категория> <вопрос>` — принудительный фильтр по категории (`HR`, `IT`, `Sales`, `Legal`, `Finance`, `Operations`, `Product`, `Support`).\n"
                "- `/report` или `/отчет` — сводный отчёт по использованию базы знаний (запросы, точность, обновления, пробелы).\n"
                "- `/sync` — принудительная синхронизация папки Google Drive (новые/обновлённые/удалённые приказы и инструкции).\n"
                f"- **Загрузить документ в базу знаний:** {self.valves.N8N_UPLOAD_FORM_URL}\n"
            )

        # Utility command: /sync (Google Drive)
        if clean_cmd in ("/sync", "/синхронизация", "/sync force", "sync", "sync force"):
            await self._emit_status(__event_emitter__, "Синхронизирую папку Google Drive с базой знаний...", done=False)
            try:
                data = await self._post_webhook(
                    self.valves.N8N_GDRIVE_SYNC_WEBHOOK_URL,
                    {"force": "force" in clean_cmd},
                    timeout=180,
                )
                await self._emit_status(__event_emitter__, "Синхронизация Google Drive завершена", done=True)
                return data.get("summary_markdown") or str(data)
            except Exception as e:
                await self._emit_status(__event_emitter__, "Ошибка синхронизации Google Drive", done=True)
                return f"Не удалось выполнить синхронизацию Google Drive: `{e}`"

        # Utility command: /report
        if clean_cmd in ("/report", "/отчет", "/отчёт", "показать отчёт /report", "показать отчет /report"):
            await self._emit_status(__event_emitter__, "Формирую аналитический отчёт из NocoDB...", done=False)
            try:
                data = await self._post_webhook(
                    self.valves.N8N_REPORT_WEBHOOK_URL,
                    {"requested_by": (__user__ or {}).get("email", "anonymous")},
                    timeout=self.valves.REQUEST_TIMEOUT_SEC,
                )
                await self._emit_status(__event_emitter__, "Отчёт сформирован", done=True)
                return data.get("report_markdown") or data.get("output") or str(data)
            except Exception as e:
                await self._emit_status(__event_emitter__, "Ошибка получения отчёта", done=True)
                return f"Не удалось получить отчёт из n8n: `{e}`"

        # Optional explicit category filter: /cat IT Как подключить VPN?
        category_override = None
        m = re.match(r"^/cat\s+([A-Za-zА-Яа-я0-9_-]+)\s+(.+)$", question, re.DOTALL)
        if m:
            category_override = m.group(1).strip()
            question = m.group(2).strip()

        user_info = __user__ or {}
        meta = __metadata__ or {}
        session_id = meta.get("chat_id") or body.get("chat_id") or f"owui-{user_info.get('id', 'anon')}"

        # Extract compact recent conversation history
        history = []
        for msg in messages[-(self.valves.HISTORY_MESSAGES + 1) : -1]:
            content = msg.get("content", "")
            if isinstance(content, list):
                content = " ".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text")
            history.append({"role": msg.get("role", "user"), "content": str(content)[:800]})

        payload = {
            "question": question,
            "category_filter": category_override,
            "session_id": session_id,
            "user_email": user_info.get("email", "employee@knowledgeflow.local"),
            "user_name": user_info.get("name", "Сотрудник"),
            "user_role": user_info.get("role", "user"),
            "history": history,
        }

        await self._emit_status(__event_emitter__, "Ищу релевантные документы в базе знаний KnowledgeFlow...", done=False)
        t0 = time.time()
        try:
            data = await self._post_webhook(
                self.valves.N8N_CHAT_WEBHOOK_URL,
                payload,
                timeout=self.valves.REQUEST_TIMEOUT_SEC,
            )
        except Exception as e:
            await self._emit_status(__event_emitter__, "Ошибка обращения к n8n RAG", done=True)
            return f"⚠️ Ошибка при обращении к сервису базы знаний n8n: `{e}`"

        elapsed_ms = int((time.time() - t0) * 1000)
        answer = data.get("answer") or data.get("output") or "Пустой ответ от сервиса базы знаний."
        sources = data.get("sources") or []
        detected_cat = data.get("detected_category") or "General"
        answered = data.get("answered", True)

        await self._emit_status(
            __event_emitter__,
            f"Готово ({elapsed_ms} мс • категория: {detected_cat} • источников: {len(sources)})",
            done=True,
        )

        # Format clean citations block if n8n didn't already embed it
        if sources and "### Источники" not in answer:
            lines = ["\n\n---\n**Источники из базы знаний:**"]
            for s in sources:
                title = s.get("title", "Документ")
                cat = s.get("category", "")
                score = s.get("score")
                uri = s.get("source_uri", "")
                score_str = f" (релевантность: {score:.2f})" if isinstance(score, (int, float)) else ""
                cat_str = f" [{cat}]" if cat else ""
                title_md = f"[{title}]({uri})" if isinstance(uri, str) and uri.startswith("http") else f"**{title}**"
                lines.append(f"- {title_md}{cat_str}{score_str}")
            answer += "\n".join(lines)

        if not answered:
            answer += (
                "\n\n> ℹ️ *Запрос автоматически зафиксирован в реестре пробелов базы знаний "
                "(NocoDB → `KB_Knowledge_Gaps`) для пополнения актуальной информацией.*"
            )

        return answer
