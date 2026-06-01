"""Rule-based reply classifier with LLM fallback."""

from __future__ import annotations

import re

CLASSIFICATIONS = ("interested", "not_interested", "unsubscribe", "ooo", "bounce", "unclear")

PATTERNS = {
    "unsubscribe": (r"\bunsubscribe\b", r"\bstop\b", r"\bremove me\b", r"\bdo not contact\b"),
    "bounce": (r"delivery status notification", r"mail delivery failed", r"undeliverable"),
    "ooo": (r"out of office", r"automatic reply", r"away from the office"),
    "not_interested": (r"not interested", r"no thanks", r"not for us", r"not right now"),
    "interested": (r"tell me more", r"sounds interesting", r"let's talk", r"schedule", r"\?"),
}


def classify_reply(raw_reply: str) -> dict[str, str]:
    text = raw_reply.lower().strip()
    for label in ("unsubscribe", "bounce", "ooo", "not_interested", "interested"):
        for pattern in PATTERNS[label]:
            if re.search(pattern, text):
                return {
                    "classification": label,
                    "confidence": "high",
                    "rationale": f"Matched pattern for {label}",
                }
    return {
        "classification": "unclear",
        "confidence": "medium",
        "rationale": "No strong signal detected",
    }
