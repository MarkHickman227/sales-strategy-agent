"""Plain-text formatters for dashboard templates."""

from __future__ import annotations

from typing import Any


def plain_pain_points(items: Any) -> str:
    if not items:
        return "No pain points defined."
    lines: list[str] = []
    for idx, item in enumerate(items, start=1):
        if isinstance(item, dict):
            lines.append(f"{idx}. {item.get('pain', '')}")
            if item.get("impact"):
                lines.append(f"   Impact: {item['impact']}")
            if item.get("cognitive_trigger"):
                lines.append(f"   Trigger: {item['cognitive_trigger']}")
            if item.get("loss_frame"):
                lines.append(f"   Loss frame: {item['loss_frame']}")
        else:
            lines.append(f"{idx}. {item}")
        lines.append("")
    return "\n".join(lines).strip()


def plain_channels(items: Any) -> str:
    if not items:
        return "No channels defined."
    lines: list[str] = []
    for item in items:
        if isinstance(item, dict):
            lines.append(
                f"• {item.get('channel', 'unknown')} (priority {item.get('priority', '?')}) — "
                f"{item.get('rationale', '')}"
            )
        else:
            lines.append(f"• {item}")
    return "\n".join(lines)


def plain_messaging_framework(data: Any) -> str:
    if not data or not isinstance(data, dict):
        return "No messaging framework defined."
    lines: list[str] = []
    if data.get("hook"):
        lines.append(f"Hook: {data['hook']}")
    for prop in data.get("value_props") or []:
        lines.append(f"  • Value: {prop}")
    for objection in data.get("objection_responses") or []:
        lines.append(f"  • Objection: {objection}")
    if data.get("cta"):
        lines.append(f"CTA: {data['cta']}")
    return "\n".join(lines) if lines else "No messaging framework defined."


def plain_trigger_map(data: Any) -> str:
    if not data or not isinstance(data, dict):
        return "No psychological trigger map defined."
    lines = []
    if data.get("primary"):
        lines.append(f"Primary: {data['primary']}")
    if data.get("secondary"):
        lines.append(f"Secondary: {data['secondary']}")
    if data.get("sequence_logic"):
        lines.append(f"Sequence logic: {data['sequence_logic']}")
    return "\n".join(lines) if lines else "No psychological trigger map defined."
