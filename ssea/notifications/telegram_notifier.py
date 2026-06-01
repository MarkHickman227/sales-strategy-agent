"""Telegram notifications for SSEA."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from ssea.config import get_settings
from ssea.database.repository import Repository

logger = logging.getLogger(__name__)


class TelegramNotifier:
    def __init__(self, repo: Repository | None = None):
        self.settings = get_settings()
        self.repo = repo or Repository()

    async def _send(self, notification_type: str, message: str) -> bool:
        payload = {"message": message, "chat_id": self.settings.telegram_chat_id}
        if not self.settings.telegram_bot_token:
            logger.info("Telegram mock (%s): %s", notification_type, message)
            self.repo.log_notification(notification_type, payload, delivered=False, error="missing_token")
            return False
        try:
            from telegram import Bot

            bot = Bot(token=self.settings.telegram_bot_token)
            await bot.send_message(chat_id=self.settings.telegram_chat_id, text=message)
            self.repo.log_notification(notification_type, payload, delivered=True)
            return True
        except Exception as exc:  # noqa: BLE001
            logger.exception("Telegram delivery failed")
            self.repo.log_notification(notification_type, payload, delivered=False, error=str(exc))
            return False

    def notify_sync(self, notification_type: str, message: str) -> bool:
        return asyncio.run(self._send(notification_type, message))

    async def strategy_draft_ready(self, strategy_id: str) -> bool:
        url = f"{self.settings.dashboard_base_url}/strategy"
        return await self._send("strategy_draft_ready", f"Strategy draft ready for review: {url}?id={strategy_id}")

    async def weekly_plan_ready(self, task_count: int, plan_id: str) -> bool:
        url = f"{self.settings.dashboard_base_url}/plan?plan_id={plan_id}"
        return await self._send(
            "weekly_plan_ready",
            f"Weekly plan ready — {task_count} tasks awaiting approval: {url}",
        )

    async def interested_reply(self, task_id: str) -> bool:
        url = f"{self.settings.dashboard_base_url}/tasks?task_id={task_id}"
        return await self._send("interested_reply", f"Interested reply detected: {url}")

    async def execution_failure(self, task_id: str, reason: str) -> bool:
        url = f"{self.settings.dashboard_base_url}/tasks?task_id={task_id}"
        return await self._send("execution_failure", f"Execution failed for task {task_id}: {reason} — {url}")
