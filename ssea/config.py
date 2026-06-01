"""SSEA configuration from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "ssea.db"


@dataclass(frozen=True)
class Settings:
    db_path: Path
    anthropic_api_key: str
    anthropic_model: str
    dashboard_user: str
    dashboard_password: str
    dashboard_port: int
    dashboard_base_url: str
    telegram_bot_token: str
    telegram_chat_id: str
    mcp_mode: str
    mcp_gmail_url: str
    mcp_calendar_url: str
    mcp_drive_url: str
    mcp_linkedin_url: str
    mcp_perplexity_url: str
    mcp_n8n_url: str
    max_emails_per_day: int
    max_dms_per_day: int
    from_email: str
    copywriter_mode: str
    planner_email_tasks: int
    planner_linkedin_tasks: int
    planner_content_tasks: int


def get_settings() -> Settings:
    return Settings(
        db_path=Path(os.getenv("SSEA_DB_PATH", str(DEFAULT_DB_PATH))),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
        dashboard_user=os.getenv("SSEA_DASHBOARD_USER", "mark"),
        dashboard_password=os.getenv("SSEA_DASHBOARD_PASSWORD") or "changeme",
        dashboard_port=int(os.getenv("SSEA_DASHBOARD_PORT", "5063")),
        dashboard_base_url=os.getenv("SSEA_DASHBOARD_BASE_URL", "http://localhost:5063"),
        telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
        telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID", "7859954078"),
        mcp_mode=os.getenv("SSEA_MCP_MODE", "mock"),
        mcp_gmail_url=os.getenv("MCP_GMAIL_URL", ""),
        mcp_calendar_url=os.getenv("MCP_CALENDAR_URL", ""),
        mcp_drive_url=os.getenv("MCP_DRIVE_URL", ""),
        mcp_linkedin_url=os.getenv("MCP_LINKEDIN_URL", ""),
        mcp_perplexity_url=os.getenv("MCP_PERPLEXITY_URL", ""),
        mcp_n8n_url=os.getenv("MCP_N8N_URL", ""),
        max_emails_per_day=int(os.getenv("SSEA_MAX_EMAILS_PER_DAY", "50")),
        max_dms_per_day=int(os.getenv("SSEA_MAX_DMS_PER_DAY", "20")),
        from_email=os.getenv("SSEA_FROM_EMAIL", "markhickman@avaloncreativeltd.com"),
        copywriter_mode=os.getenv("SSEA_COPYWRITER_MODE", "intelligent"),
        planner_email_tasks=int(os.getenv("SSEA_PLANNER_EMAIL_TASKS", "12")),
        planner_linkedin_tasks=int(os.getenv("SSEA_PLANNER_LINKEDIN_TASKS", "7")),
        planner_content_tasks=int(os.getenv("SSEA_PLANNER_CONTENT_TASKS", "2")),
    )
