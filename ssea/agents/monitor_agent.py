"""Monitor Agent — reply ingestion and performance metrics."""

from __future__ import annotations

import asyncio
import uuid
from datetime import date, timedelta
from typing import Any

from ssea.database.repository import Repository
from ssea.mcp.mcp_client import MCPClient
from ssea.notifications.telegram_notifier import TelegramNotifier
from ssea.services.interested_reply_handler import handle_interested_reply
from ssea.services.performance_calculator import calculate_weekly_metrics
from ssea.services.reply_classifier import classify_reply
from ssea.services.suppression_handler import handle_suppression


class MonitorAgent:
    def __init__(self, repo: Repository | None = None):
        self.repo = repo or Repository()
        self.mcp = MCPClient()
        self.notifier = TelegramNotifier(self.repo)

    async def run(self) -> dict[str, Any]:
        plan = self.repo.get_latest_plan()
        if not plan:
            raise ValueError("No tactical plan found")

        gmail = await self.mcp.gmail_read_inbox()
        linkedin = await self.mcp.linkedin_read_inbox()
        messages = []
        messages.extend(gmail.data.get("messages", []))
        messages.extend(linkedin.data.get("messages", []))

        if not messages and self.mcp.mock_mode:
            plan_tasks = self.repo.list_tasks(plan_id=plan["id"])
            if plan_tasks:
                sample_task_id = plan_tasks[0]["id"]
                messages = [
                    {"task_id": sample_task_id, "channel": "email", "body": "Tell me more?"},
                    {"task_id": sample_task_id, "channel": "email", "body": "Please unsubscribe"},
                ]

        interested_count = 0
        for message in messages:
            task_id = message.get("task_id")
            if not task_id:
                continue
            task = self.repo.get_task(task_id)
            classification = classify_reply(message.get("body", ""))
            self.repo.create_reply_event(
                {
                    "id": str(uuid.uuid4()),
                    "task_id": task_id,
                    "channel": message.get("channel", "email"),
                    "raw_reply": message.get("body", ""),
                    "classification": classification["classification"],
                }
            )
            handle_suppression(self.repo, task.get("lead_email") if task else None, classification["classification"])
            if classification["classification"] == "interested":
                interested_count += 1
                await self.notifier.interested_reply(task_id)
                if task:
                    await handle_interested_reply(self.repo, self.mcp, task, message.get("body", ""))

        monday = date.today() - timedelta(days=date.today().weekday())
        metric = calculate_weekly_metrics(self.repo, plan["id"], monday.isoformat())

        report = f"Weekly SSEA report for {monday.isoformat()}\nReply rate: {metric['reply_rate']:.2%}"
        await self.mcp.drive_write_file(f"/SSEA/reports/{monday.isoformat()}.md", report)
        await self.mcp.calendar_create_event(
            title=f"SSEA Week Review — {monday.isoformat()}",
            start=f"{monday.isoformat()}T17:00:00",
            end=f"{monday.isoformat()}T17:30:00",
            notes="Weekly performance review",
        )

        return {"metric": metric, "interested_count": interested_count, "messages_processed": len(messages)}


def run_monitor_agent() -> dict[str, Any]:
    return asyncio.run(MonitorAgent().run())
