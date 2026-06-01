#!/usr/bin/env python3
"""Run SSEA agents from cron or n8n."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ssea.agents.adaptation_agent import AdaptationAgent
from ssea.agents.execution_service import ExecutionService
from ssea.agents.monitor_agent import MonitorAgent
from ssea.agents.planner_agent import PlannerAgent
from ssea.agents.strategy_agent import StrategyAgent
from ssea.database.db_init import init_db
from ssea.database.repository import Repository


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an SSEA agent")
    parser.add_argument(
        "agent",
        choices=["strategy", "planner", "monitor", "adaptation", "execution", "weekly-cycle"],
        help="Agent to run",
    )
    parser.add_argument("--product-id", help="Product ID (required for strategy agent)")
    args = parser.parse_args()

    init_db()
    repo = Repository()

    if args.agent == "strategy":
        if not args.product_id:
            parser.error("--product-id is required for strategy agent")
        result = asyncio.run(StrategyAgent(repo).run(args.product_id))
        print(result)
        return

    if args.agent == "planner":
        result = asyncio.run(PlannerAgent(repo).run())
        print(result)
        return

    if args.agent == "monitor":
        result = asyncio.run(MonitorAgent(repo).run())
        print(result)
        return

    if args.agent == "adaptation":
        result = AdaptationAgent(repo).run()
        print(result)
        return

    if args.agent == "execution":
        results = asyncio.run(ExecutionService(repo).dispatch_approved_tasks())
        print(results)
        return

    if args.agent == "weekly-cycle":
        monitor_result = asyncio.run(MonitorAgent(repo).run())
        adaptation_result = AdaptationAgent(repo).run()
        print({"monitor": monitor_result, "adaptation": adaptation_result})


if __name__ == "__main__":
    main()
