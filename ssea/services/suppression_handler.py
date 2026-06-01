"""Suppress leads on unsubscribe replies."""

from __future__ import annotations

from ssea.database.repository import Repository


def handle_suppression(repo: Repository, lead_email: str | None, classification: str) -> None:
    if classification == "unsubscribe" and lead_email:
        repo.suppress_lead(lead_email, "unsubscribe_reply")
