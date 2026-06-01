"""Channel switching logic for follow-up sequences."""

from __future__ import annotations


def select_channel_for_touch(touch_number: int, primary_channel: str = "email") -> str:
    if touch_number >= 3 and primary_channel == "email":
        return "linkedin"
    if touch_number >= 3 and primary_channel == "linkedin":
        return "email"
    return primary_channel
