"""Anthropic LLM helper with JSON parsing."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from ssea.config import get_settings

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = None

    @property
    def client(self):
        if self._client is None:
            if not self.settings.anthropic_api_key:
                return None
            import anthropic

            self._client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)
        return self._client

    def complete_json(self, system_prompt: str, user_prompt: str, timeout: float = 30.0) -> dict[str, Any]:
        if self.client is None:
            logger.warning("ANTHROPIC_API_KEY not set; returning mock JSON response")
            return {}

        response = self.client.messages.create(
            model=self.settings.anthropic_model,
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            timeout=timeout,
        )
        text = response.content[0].text.strip()
        return self._parse_json(text)

    @staticmethod
    def _parse_json(text: str) -> dict[str, Any]:
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            raise
