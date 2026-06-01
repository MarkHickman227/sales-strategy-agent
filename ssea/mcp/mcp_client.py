"""MCP client wrapper with live and mock modes."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import httpx

from ssea.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class MCPResult:
    ok: bool
    data: dict[str, Any]
    error: str | None = None


class MCPClient:
    """Async-friendly MCP wrapper. Uses mock responses when SSEA_MCP_MODE=mock."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.mock_mode = self.settings.mcp_mode.lower() == "mock"

    async def _call(self, server: str, tool: str, payload: dict[str, Any]) -> MCPResult:
        if self.mock_mode:
            return MCPResult(ok=True, data={"server": server, "tool": tool, "mock": True, **payload})

        url_map = {
            "gmail": self.settings.mcp_gmail_url,
            "calendar": self.settings.mcp_calendar_url,
            "drive": self.settings.mcp_drive_url,
            "linkedin": self.settings.mcp_linkedin_url,
            "perplexity": self.settings.mcp_perplexity_url,
            "n8n": self.settings.mcp_n8n_url,
        }
        endpoint = url_map.get(server, "")
        if not endpoint:
            msg = f"MCP server URL not configured for {server}"
            logger.error(msg)
            return MCPResult(ok=False, data={}, error=msg)

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{endpoint.rstrip('/')}/tools/{tool}",
                    json=payload,
                )
                response.raise_for_status()
                return MCPResult(ok=True, data=response.json())
        except Exception as exc:  # noqa: BLE001 - log and fallback per TDR
            logger.exception("MCP call failed for %s.%s", server, tool)
            return MCPResult(ok=False, data={}, error=str(exc))

    async def gmail_read_inbox(self, since: str | None = None) -> MCPResult:
        return await self._call("gmail", "read_inbox", {"since": since})

    async def gmail_send_email(self, to: str, subject: str, body: str) -> MCPResult:
        return await self._call(
            "gmail",
            "send_email",
            {"to": to, "subject": subject, "body": body, "from": self.settings.from_email},
        )

    async def calendar_check_availability(self, days: int = 5) -> MCPResult:
        return await self._call("calendar", "check_availability", {"days": days})

    async def calendar_create_event(self, title: str, start: str, end: str, notes: str = "") -> MCPResult:
        return await self._call(
            "calendar",
            "create_event",
            {"title": title, "start": start, "end": end, "notes": notes},
        )

    async def drive_read_file(self, file_id: str) -> MCPResult:
        return await self._call("drive", "read_file", {"file_id": file_id})

    async def drive_write_file(self, path: str, content: str) -> MCPResult:
        return await self._call("drive", "write_file", {"path": path, "content": content})

    async def linkedin_read_inbox(self) -> MCPResult:
        return await self._call("linkedin", "read_inbox", {})

    async def linkedin_send_dm(self, profile_url: str, message: str) -> MCPResult:
        return await self._call("linkedin", "send_dm", {"profile_url": profile_url, "message": message})

    async def linkedin_post_content(self, text: str) -> MCPResult:
        return await self._call("linkedin", "post_content", {"text": text})

    async def perplexity_research(self, query: str) -> MCPResult:
        result = await self._call("perplexity", "research", {"query": query})
        if result.ok:
            return result
        logger.warning("Perplexity MCP unavailable; using fallback summary")
        return MCPResult(
            ok=True,
            data={
                "summary": f"Fallback research summary for: {query}",
                "fallback": True,
            },
        )

    async def n8n_trigger_workflow(self, workflow_id: str, payload: dict[str, Any] | None = None) -> MCPResult:
        return await self._call("n8n", "trigger_workflow", {"workflow_id": workflow_id, "payload": payload or {}})
