"""Dispatch retry handling."""

from __future__ import annotations

import asyncio
import logging

logger = logging.getLogger(__name__)


async def retry_once(coro_factory, delay_seconds: int = 1800):
    try:
        return await coro_factory()
    except Exception as first_error:  # noqa: BLE001
        logger.warning("First dispatch attempt failed: %s", first_error)
        await asyncio.sleep(min(delay_seconds, 5))
        return await coro_factory()
