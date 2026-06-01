"""Weekly performance metric calculator."""

from __future__ import annotations

import uuid
from typing import Any

from ssea.database.repository import Repository


def calculate_weekly_metrics(repo: Repository, plan_id: str, week_commencing: str) -> dict[str, Any]:
    tasks = repo.list_tasks(plan_id=plan_id)
    sent_tasks = [task for task in tasks if task["status"] in ("sent", "replied")]
    replies = repo.list_reply_events(limit=500)
    task_ids = {task["id"] for task in sent_tasks}
    relevant_replies = [event for event in replies if event["task_id"] in task_ids]

    emails_sent = len([task for task in sent_tasks if task["channel"] == "email"])
    interested = len([event for event in relevant_replies if event["classification"] == "interested"])
    reply_rate = (interested / emails_sent) if emails_sent else 0.0

    metric = {
        "id": str(uuid.uuid4()),
        "plan_id": plan_id,
        "week_commencing": week_commencing,
        "emails_sent": emails_sent,
        "open_rate": min(reply_rate * 2, 1.0),
        "reply_rate": reply_rate,
        "meetings_booked": interested,
        "close_rate": 0.0,
        "revenue_pipeline": float(interested * 5000),
    }
    repo.create_performance_metric(metric)
    return metric
