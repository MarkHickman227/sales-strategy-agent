"""Planner Agent — weekly tactical plan generation."""

from __future__ import annotations

import asyncio
import uuid
from datetime import date, timedelta
from typing import Any

from ssea.agents.copywriter_agent import CopywriterAgent
from ssea.config import get_settings
from ssea.database.repository import Repository
from ssea.notifications.telegram_notifier import TelegramNotifier
from ssea.services.channel_switcher import select_channel_for_touch


class PlannerAgent:
    def __init__(self, repo: Repository | None = None):
        self.repo = repo or Repository()
        settings = get_settings()
        self.email_tasks = settings.planner_email_tasks
        self.linkedin_tasks = settings.planner_linkedin_tasks
        self.content_tasks = settings.planner_content_tasks
        self.copywriter = CopywriterAgent(self.repo)
        self.notifier = TelegramNotifier(self.repo)

    async def run(self) -> dict[str, Any]:
        strategy = self.repo.get_active_strategy()
        if not strategy:
            self.notifier.notify_sync("planner_alert", "No active strategy — please create one.")
            raise ValueError("No active strategy")

        monday = date.today() - timedelta(days=date.today().weekday())
        plan_id = str(uuid.uuid4())
        self.repo.create_tactical_plan(
            {
                "id": plan_id,
                "strategy_id": strategy["id"],
                "week_commencing": monday.isoformat(),
                "status": "planned",
            }
        )

        segments = ["Primary ICP", "Secondary ICP", "Warm referrals"]
        created_tasks: list[dict[str, Any]] = []

        def add_task(task_type: str, channel: str, segment: str, sequence_position: int) -> None:
            task_id = str(uuid.uuid4())
            task = {
                "id": task_id,
                "plan_id": plan_id,
                "type": task_type,
                "channel": channel,
                "target_segment": segment,
                "copy": "",
                "status": "pending",
                "approved_by_human": False,
                "sequence_position": sequence_position,
            }
            self.repo.create_task(task)
            self.copywriter.generate_for_task(task, strategy, sequence_position=sequence_position)
            created_tasks.append(task)

        for idx in range(1, self.email_tasks + 1):
            add_task("cold_email", "email", segments[idx % len(segments)], min(idx, 4))

        for idx in range(1, self.linkedin_tasks + 1):
            channel = select_channel_for_touch(min(idx, 4), "linkedin")
            add_task("linkedin_dm", channel, segments[idx % len(segments)], min(idx, 4))

        for idx in range(1, self.content_tasks + 1):
            add_task("content", "content", "Thought leadership audience", 1)

        await self.notifier.weekly_plan_ready(len(created_tasks), plan_id)
        return {"plan_id": plan_id, "task_count": len(created_tasks)}


def run_planner_agent() -> dict[str, Any]:
    return asyncio.run(PlannerAgent().run())
