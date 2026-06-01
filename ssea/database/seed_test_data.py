"""Seed data for local development and tests."""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime, timedelta

from ssea.database.db_init import init_db
from ssea.database.repository import Repository


def seed(db_path=None) -> dict[str, str]:
    init_db(db_path)
    repo = Repository(db_path)

    product_a_id = str(uuid.uuid4())
    product_b_id = str(uuid.uuid4())
    repo.create_product(
        {
            "id": product_a_id,
            "name": "AI Workflow Pack — Law Firms",
            "description": "Pre-built n8n + Claude workflows for legal ops automation.",
            "icp": "UK law firms, 10-200 staff, managing partner or ops lead",
            "pricing_tier": "core",
            "pricing_value": "£2,500 one-time",
            "positioning": "Automate client intake and matter updates without hiring developers.",
        }
    )
    repo.create_product(
        {
            "id": product_b_id,
            "name": "Pre-Sales Intelligence SaaS",
            "description": "Prospect research and brief generation for B2B consultants.",
            "icp": "Solo consultants and boutique firms selling £5k+ engagements",
            "pricing_tier": "premium",
            "pricing_value": "£1,800/month",
            "positioning": "Walk into every call knowing their pain before they tell you.",
        }
    )

    strategy_id = str(uuid.uuid4())
    repo.create_strategy(
        {
            "id": strategy_id,
            "product_id": product_a_id,
            "status": "active",
            "pain_points": [
                {
                    "pain": "Manual client intake wastes billable hours",
                    "impact": "Partners lose 6+ hours/week to admin",
                    "cognitive_trigger": "loss aversion",
                    "loss_frame": "You are losing £12k/month in unbilled partner time",
                }
            ],
            "channels": [
                {"channel": "email", "priority": 1, "rationale": "Decision makers check email daily"},
                {"channel": "linkedin", "priority": 2, "rationale": "Legal ops leads are active on LinkedIn"},
            ],
            "messaging_framework": {
                "hook": "Most firms bleed billable hours on intake admin",
                "value_props": ["Automate intake in 48 hours", "No developer required"],
                "objection_responses": ["We integrate with your existing stack"],
                "cta": "Worth a 15-minute look this week?",
            },
            "psychological_trigger_map": {
                "primary": "loss aversion",
                "secondary": "status anxiety",
                "sequence_logic": "Empathy → loss frame → micro-yes CTA",
            },
            "research_summary": "UK legal tech adoption up 18% YoY; intake automation is top-3 ops priority.",
        }
    )

    monday = date.today() - timedelta(days=date.today().weekday())
    plan_id = str(uuid.uuid4())
    repo.create_tactical_plan(
        {
            "id": plan_id,
            "strategy_id": strategy_id,
            "week_commencing": monday.isoformat(),
            "status": "planned",
        }
    )

    task_specs = [
        ("cold_email", "email", "Managing Partners — 50-200 staff"),
        ("linkedin_dm", "linkedin", "Legal Ops Directors"),
        ("follow_up", "email", "Managing Partners — 50-200 staff"),
        ("content", "content", "UK Legal Tech"),
        ("qualification", "email", "Boutique firms — 10-50 staff"),
    ]
    task_ids = []
    for idx, (task_type, channel, segment) in enumerate(task_specs, start=1):
        task_id = str(uuid.uuid4())
        task_ids.append(task_id)
        repo.create_task(
            {
                "id": task_id,
                "plan_id": plan_id,
                "type": task_type,
                "channel": channel,
                "target_segment": segment,
                "subject_line": "Billable hours leaking" if channel == "email" else None,
                "copy": f"Sample validated copy for {segment}. You are losing billable hours every week. Worth a quick look?",
                "status": "pending",
                "approved_by_human": False,
                "validation_passed": True,
                "validation_notes": json.dumps(["pattern_interrupt", "empathy", "loss_framing", "single_cta"]),
                "sequence_position": idx,
            }
        )

    return {
        "product_a_id": product_a_id,
        "product_b_id": product_b_id,
        "strategy_id": strategy_id,
        "plan_id": plan_id,
        "task_ids": task_ids,
    }


if __name__ == "__main__":
    ids = seed()
    print("Seed complete:", ids)
