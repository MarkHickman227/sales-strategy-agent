"""Strategy Agent — market research + strategy formation."""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

from ssea.database.repository import Repository
from ssea.mcp.mcp_client import MCPClient
from ssea.notifications.telegram_notifier import TelegramNotifier
from ssea.services.llm_client import LLMClient
from ssea.services.system_prompt_builder import build_strategy_prompt


class StrategyAgent:
    def __init__(self, repo: Repository | None = None):
        self.repo = repo or Repository()
        self.mcp = MCPClient()
        self.llm = LLMClient()
        self.notifier = TelegramNotifier(self.repo)

    async def run(self, product_id: str) -> dict[str, Any]:
        product = self.repo.get_product(product_id)
        if not product:
            raise ValueError(f"Product not found: {product_id}")

        research_query = (
            f"{product['name']} market trends UK {product['icp']} competitors pricing objections"
        )
        research = await self.mcp.perplexity_research(research_query)
        research_summary = research.data.get("summary", "No research available")

        system_prompt = build_strategy_prompt(product, research_summary)
        user_prompt = "Generate the strategy JSON now."
        strategy_json = self.llm.complete_json(system_prompt, user_prompt)

        if not strategy_json:
            strategy_json = self._fallback_strategy(product, research_summary)

        strategy_id = str(uuid.uuid4())
        strategy = {
            "id": strategy_id,
            "product_id": product_id,
            "status": "draft",
            "pain_points": strategy_json.get("pain_points", []),
            "channels": strategy_json.get("channel_priorities", []),
            "messaging_framework": strategy_json.get("messaging_framework", {}),
            "psychological_trigger_map": strategy_json.get("psychological_trigger_map", {}),
            "research_summary": research_summary,
        }
        self.repo.create_strategy(strategy)
        await self.notifier.strategy_draft_ready(strategy_id)
        return strategy

    @staticmethod
    def _fallback_strategy(product: dict[str, Any], research_summary: str) -> dict[str, Any]:
        return {
            "pain_points": [
                {
                    "pain": f"{product['icp']} struggle to execute consistent outreach",
                    "impact": "Pipeline stalls between campaigns",
                    "cognitive_trigger": "loss aversion",
                    "loss_frame": "You are losing qualified meetings every week",
                }
            ],
            "channel_priorities": [
                {"channel": "email", "priority": 1, "rationale": "Direct access to decision makers"},
                {"channel": "linkedin", "priority": 2, "rationale": "High visibility for consultants"},
            ],
            "messaging_framework": {
                "hook": product["positioning"],
                "value_props": [product["description"]],
                "objection_responses": ["We can start with a low-risk pilot"],
                "cta": "Open to a 15-minute conversation this week?",
            },
            "psychological_trigger_map": {
                "primary": "loss aversion",
                "secondary": "status anxiety",
                "sequence_logic": "Empathy → loss frame → micro-yes CTA",
            },
            "research_summary": research_summary,
        }


def run_strategy_agent(product_id: str) -> dict[str, Any]:
    return asyncio.run(StrategyAgent().run(product_id))
