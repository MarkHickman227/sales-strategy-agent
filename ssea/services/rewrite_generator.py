"""Generate rewrite instructions from adaptation diagnosis."""

from __future__ import annotations

from typing import Any


def build_rewrite_payload(recommendation: dict[str, Any]) -> dict[str, str]:
    return {
        "instruction": recommendation.get("rewrite_instruction", ""),
        "focus": recommendation.get("specific_fix", ""),
        "failure_type": recommendation.get("failure_type", "content"),
    }
