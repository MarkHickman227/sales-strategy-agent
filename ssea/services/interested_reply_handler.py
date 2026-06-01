"""Handle interested replies with calendar slots and HITL follow-up draft."""

from __future__ import annotations

import uuid
from typing import Any

from ssea.database.repository import Repository
from ssea.mcp.mcp_client import MCPClient


async def handle_interested_reply(
    repo: Repository,
    mcp: MCPClient,
    task: dict[str, Any],
    raw_reply: str,
) -> dict[str, Any]:
    availability = await mcp.calendar_check_availability(days=5)
    slots = availability.data.get("slots") or [
        "Tuesday 10:00",
        "Wednesday 14:00",
        "Thursday 11:00",
    ]

    slot_text = ", ".join(slots[:3])
    body = (
        f"Thanks for getting back to me — good to hear you're open to exploring this.\n\n"
        f"I had a look at my calendar and can do {slot_text}.\n\n"
        f"Which works best for a quick 15-minute call?"
    )

    followup_id = str(uuid.uuid4())
    repo.create_task(
        {
            "id": followup_id,
            "plan_id": task["plan_id"],
            "type": "follow_up",
            "channel": task["channel"],
            "target_segment": task["target_segment"],
            "subject_line": "Re: quick call slots" if task["channel"] == "email" else None,
            "copy": body,
            "status": "pending",
            "approved_by_human": False,
            "validation_passed": True,
            "validation_notes": '["interested_reply_followup"]',
            "sequence_position": (task.get("sequence_position") or 1) + 1,
            "lead_email": task.get("lead_email"),
        }
    )
    repo.log_audit(
        "reply_event",
        followup_id,
        "interested_followup_created",
        raw_reply[:500],
    )
    return {"followup_task_id": followup_id, "proposed_slots": slots[:3]}
