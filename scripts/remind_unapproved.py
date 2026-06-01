#!/usr/bin/env python3
"""Send reminder if weekly plan still has unapproved tasks on Wednesday."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ssea.database.repository import Repository
from ssea.notifications.telegram_notifier import TelegramNotifier


def main() -> None:
    if date.today().weekday() != 2:
        print("Not Wednesday — skipping reminder")
        return

    repo = Repository()
    pending = repo.list_tasks(status="pending")
    if not pending:
        print("No pending tasks")
        return

    notifier = TelegramNotifier(repo)
    plan = repo.get_latest_plan()
    plan_id = plan["id"] if plan else "unknown"
    message = (
        f"Reminder: {len(pending)} tasks still awaiting approval for plan {plan_id[:8]}... "
        f"Review at dashboard/plan"
    )
    notifier.notify_sync("approval_reminder", message)
    print(f"Sent reminder for {len(pending)} pending tasks")


if __name__ == "__main__":
    main()
