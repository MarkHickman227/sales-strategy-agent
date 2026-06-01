"""Execution rate limiting."""

from __future__ import annotations

from ssea.config import get_settings
from ssea.database.repository import Repository


class RateLimiter:
    def __init__(self, repo: Repository | None = None):
        self.repo = repo or Repository()
        self.settings = get_settings()

    def can_send(self, channel: str) -> bool:
        if channel == "email":
            return self.repo.count_sent_today("email") < self.settings.max_emails_per_day
        if channel == "linkedin":
            return self.repo.count_sent_today("linkedin") < self.settings.max_dms_per_day
        return True
