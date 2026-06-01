"""Execution service — dispatches approved tasks with HITL and rate limits."""

from __future__ import annotations

import asyncio
from typing import Any

from ssea.database.repository import Repository
from ssea.mcp.mcp_client import MCPClient
from ssea.notifications.telegram_notifier import TelegramNotifier
from ssea.services.rate_limiter import RateLimiter
from ssea.services.retry_handler import retry_once


class ExecutionService:
    def __init__(self, repo: Repository | None = None):
        self.repo = repo or Repository()
        self.mcp = MCPClient()
        self.rate_limiter = RateLimiter(self.repo)
        self.notifier = TelegramNotifier(self.repo)

    async def dispatch_task(self, task_id: str) -> dict[str, Any]:
        task = self.repo.get_task(task_id)
        if not task:
            raise ValueError("Task not found")
        if not task["approved_by_human"]:
            raise PermissionError("Task cannot be dispatched without HITL approval")
        if self.repo.is_lead_suppressed(task.get("lead_email")):
            raise PermissionError("Lead is suppressed")
        if self.repo.lead_contacted_within_days(task.get("lead_email"), days=14):
            return {"task_id": task_id, "status": "skipped", "reason": "contacted_within_14_days"}

        if not self.rate_limiter.can_send(task["channel"]):
            return {"task_id": task_id, "status": "queued", "reason": "rate_limit"}

        async def send_once():
            if task["channel"] == "email":
                return await self.mcp.gmail_send_email(
                    to=task.get("lead_email") or "prospect@example.com",
                    subject=task.get("subject_line") or "Quick question",
                    body=task["copy"],
                )
            if task["channel"] == "linkedin":
                return await self.mcp.linkedin_send_dm(
                    profile_url=task.get("lead_email") or "https://linkedin.com/in/example",
                    message=task["copy"],
                )
            if task["channel"] == "content":
                return await self.mcp.linkedin_post_content(task["copy"])
            raise ValueError(f"Unsupported channel: {task['channel']}")

        try:
            result = await retry_once(send_once, delay_seconds=1)
            if result.ok:
                self.repo.mark_task_sent(task_id)
                return {"task_id": task_id, "status": "sent"}
            self.repo.mark_task_bounced(task_id)
            await self.notifier.execution_failure(task_id, result.error or "unknown error")
            return {"task_id": task_id, "status": "bounced", "error": result.error}
        except Exception as exc:  # noqa: BLE001
            self.repo.mark_task_bounced(task_id)
            await self.notifier.execution_failure(task_id, str(exc))
            return {"task_id": task_id, "status": "bounced", "error": str(exc)}

    async def dispatch_approved_tasks(self) -> list[dict[str, Any]]:
        tasks = self.repo.get_approved_pending_dispatch()
        results = []
        for task in tasks:
            results.append(await self.dispatch_task(task["id"]))
        return results


def run_execution_batch() -> list[dict[str, Any]]:
    return asyncio.run(ExecutionService().dispatch_approved_tasks())
