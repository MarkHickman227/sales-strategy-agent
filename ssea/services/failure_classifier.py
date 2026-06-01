"""Failure taxonomy classifier for adaptation."""

from __future__ import annotations


def classify_failure(open_rate: float, reply_rate: float, copy_length: int) -> str:
    if copy_length > 900:
        return "structural"
    if open_rate < 0.2 and reply_rate < 0.03:
        return "psychological"
    return "content"
