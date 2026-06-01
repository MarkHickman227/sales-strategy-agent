#!/usr/bin/env python3
"""Validate SSEA environment before production deployment."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

REQUIRED_FOR_LIVE = [
    "ANTHROPIC_API_KEY",
    "SSEA_DASHBOARD_PASSWORD",
    "TELEGRAM_BOT_TOKEN",
]

RECOMMENDED_FOR_LIVE = [
    "MCP_GMAIL_URL",
    "MCP_CALENDAR_URL",
    "MCP_DRIVE_URL",
    "MCP_LINKEDIN_URL",
    "MCP_PERPLEXITY_URL",
    "MCP_N8N_URL",
]


def main() -> None:
    mode = os.getenv("SSEA_MCP_MODE", "mock")
    errors: list[str] = []
    warnings: list[str] = []

    if os.getenv("SSEA_DASHBOARD_PASSWORD") in (None, "", "changeme"):
        errors.append("SSEA_DASHBOARD_PASSWORD must be set to a strong value")

    if mode == "live":
        for key in REQUIRED_FOR_LIVE:
            if not os.getenv(key):
                errors.append(f"Missing required env var for live mode: {key}")
        for key in RECOMMENDED_FOR_LIVE:
            if not os.getenv(key):
                warnings.append(f"Missing recommended MCP URL: {key}")

    db_path = Path(os.getenv("SSEA_DB_PATH", str(ROOT / "data" / "ssea.db")))
    if not db_path.parent.exists():
        warnings.append(f"Database directory will be created: {db_path.parent}")

    print(f"SSEA env validation (mode={mode})")
    for warning in warnings:
        print(f"WARN: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if errors:
        sys.exit(1)
    print("OK: environment ready")


if __name__ == "__main__":
    main()
