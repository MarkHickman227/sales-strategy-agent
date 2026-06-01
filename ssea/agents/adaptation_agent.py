"""Adaptation Agent — diagnose underperformance and recommend fixes."""

from __future__ import annotations

import uuid
from typing import Any

from ssea.database.repository import Repository
from ssea.services.failure_classifier import classify_failure
from ssea.services.llm_client import LLMClient
from ssea.services.system_prompt_builder import build_adaptation_prompt


class AdaptationAgent:
    def __init__(self, repo: Repository | None = None):
        self.repo = repo or Repository()
        self.llm = LLMClient()

    def run(self) -> dict[str, Any] | None:
        strategy = self.repo.get_active_strategy()
        if not strategy:
            return None

        metrics = self.repo.list_performance_metrics(limit=2)
        if len(metrics) < 2:
            return None

        week1, week2 = metrics[1], metrics[0]
        tasks = self.repo.list_tasks()
        touch1 = tasks[0]["copy"] if tasks else ""

        failure_type = classify_failure(week1["open_rate"], week1["reply_rate"], len(touch1))
        prompt = build_adaptation_prompt("Primary outreach sequence", week1, week2, touch1)
        diagnosis = self.llm.complete_json(prompt, "Return diagnosis JSON only.")
        if not diagnosis:
            diagnosis = {
                "failure_type": failure_type,
                "diagnosis": "Reply rate below threshold for two consecutive weeks.",
                "specific_fix": "Rewrite opening hook with stronger loss framing.",
                "rewrite_instruction": "Lead with empathy, then quantify weekly loss, end with one question.",
            }

        rec_id = str(uuid.uuid4())
        recommendation = {
            "id": rec_id,
            "strategy_id": strategy["id"],
            "failure_type": diagnosis.get("failure_type", failure_type),
            "diagnosis": diagnosis.get("diagnosis", ""),
            "specific_fix": diagnosis.get("specific_fix", ""),
            "rewrite_instruction": diagnosis.get("rewrite_instruction", ""),
            "status": "pending",
        }
        self.repo.create_adaptation_recommendation(recommendation)
        return recommendation


def run_adaptation_agent() -> dict[str, Any] | None:
    return AdaptationAgent().run()
