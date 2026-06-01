"""Flask dashboard for SSEA."""

from __future__ import annotations

import csv
import io
import json
import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from ssea.agents.adaptation_agent import AdaptationAgent
from ssea.agents.execution_service import ExecutionService
from ssea.agents.monitor_agent import MonitorAgent
from ssea.agents.planner_agent import PlannerAgent
from ssea.agents.strategy_agent import StrategyAgent
from ssea.config import get_settings
from ssea.dashboard.auth import requires_auth
from ssea.dashboard import formatters
from ssea.database.db_init import init_db
from ssea.database.repository import Repository


def create_app() -> Flask:
    init_db()
    repo = Repository()
    settings = get_settings()

    app = Flask(
        __name__,
        template_folder=str(Path(__file__).parent / "templates"),
        static_folder=str(Path(__file__).parent / "static"),
    )
    app.secret_key = os.getenv("SSEA_FLASK_SECRET", "ssea-dev-secret-change-in-production")
    app.jinja_env.filters["plain_pain_points"] = formatters.plain_pain_points
    app.jinja_env.filters["plain_channels"] = formatters.plain_channels
    app.jinja_env.filters["plain_messaging"] = formatters.plain_messaging_framework
    app.jinja_env.filters["plain_triggers"] = formatters.plain_trigger_map

    @app.route("/")
    @requires_auth
    def index():
        return redirect(url_for("strategy_view"))

    @app.route("/strategy")
    @requires_auth
    def strategy_view():
        strategy = repo.get_active_strategy()
        if not strategy:
            strategy_id = request.args.get("id")
            if strategy_id:
                strategy = repo.get_strategy(strategy_id)
        products = repo.list_products()
        drafts = repo.list_strategies(status="draft")
        all_strategies = repo.list_strategies()
        return render_template(
            "strategy.html",
            strategy=strategy,
            products=products,
            drafts=drafts,
            all_strategies=all_strategies,
        )

    @app.route("/products/new", methods=["GET", "POST"])
    @requires_auth
    def create_product():
        if request.method == "GET":
            return render_template("product_form.html")

        import uuid

        product_id = str(uuid.uuid4())
        repo.create_product(
            {
                "id": product_id,
                "name": request.form["name"],
                "description": request.form["description"],
                "icp": request.form["icp"],
                "pricing_tier": request.form["pricing_tier"],
                "pricing_value": request.form["pricing_value"],
                "positioning": request.form["positioning"],
            }
        )
        return redirect(url_for("strategy_view"))

    @app.route("/strategy/generate/<product_id>", methods=["POST"])
    @requires_auth
    def generate_strategy(product_id: str):
        import asyncio

        try:
            result = asyncio.run(StrategyAgent(repo).run(product_id))
            flash(f"Strategy draft created ({result['id'][:8]}…). Review and Activate.", "success")
        except Exception as exc:  # noqa: BLE001
            flash(f"Strategy generation failed: {exc}", "error")
        return redirect(url_for("strategy_view"))

    @app.route("/plan")
    @requires_auth
    def plan_view():
        plan = repo.get_latest_plan()
        tasks = repo.list_tasks(plan_id=plan["id"]) if plan else []
        active = repo.get_active_strategy()
        return render_template(
            "plan.html",
            plan=plan,
            tasks=tasks,
            active_strategy=active,
            mcp_mode=settings.mcp_mode,
        )

    @app.route("/performance")
    @requires_auth
    def performance_view():
        metrics = repo.list_performance_metrics(limit=8)
        return render_template("performance.html", metrics=metrics)

    @app.route("/adaptation")
    @requires_auth
    def adaptation_view():
        recommendations = repo.list_adaptation_recommendations()
        return render_template("adaptation.html", recommendations=recommendations)

    @app.route("/replies")
    @requires_auth
    def replies_view():
        unclear = repo.list_reply_events(limit=50, classification="unclear")
        all_replies = repo.list_reply_events(limit=50)
        return render_template("replies.html", unclear=unclear, all_replies=all_replies)

    @app.route("/replies/<event_id>/classify/<classification>", methods=["POST"])
    @requires_auth
    def classify_reply_manual(event_id: str, classification: str):
        allowed = {"interested", "not_interested", "unsubscribe", "ooo", "bounce", "unclear"}
        if classification in allowed:
            repo.update_reply_classification(event_id, classification)
        return redirect(url_for("replies_view"))

    @app.route("/tasks")
    @requires_auth
    def tasks_view():
        tasks = repo.list_tasks()
        return render_template("tasks.html", tasks=tasks)

    @app.route("/tasks/<task_id>/approve", methods=["POST"])
    @requires_auth
    def approve_task(task_id: str):
        repo.approve_task(task_id)
        return redirect(url_for("plan_view"))

    @app.route("/tasks/<task_id>/reject", methods=["POST"])
    @requires_auth
    def reject_task(task_id: str):
        note = request.form.get("note", "Rejected by operator")
        repo.reject_task(task_id, note)

        task = repo.get_task(task_id)
        plan = repo.get_latest_plan()
        strategy = repo.get_active_strategy()
        if task and strategy:
            from ssea.agents.copywriter_agent import CopywriterAgent

            CopywriterAgent(repo).generate_for_task(
                {**task, "status": "pending"},
                strategy,
                sequence_position=task.get("sequence_position") or 1,
            )
            repo.log_audit("task", task_id, "regenerated_after_reject", note)

        return redirect(url_for("plan_view"))

    @app.route("/tasks/approve-all", methods=["POST"])
    @requires_auth
    def approve_all():
        for task in repo.list_tasks(status="pending"):
            repo.approve_task(task["id"])
        return redirect(url_for("plan_view"))

    @app.route("/tasks/dispatch-approved", methods=["POST"])
    @requires_auth
    def dispatch_approved():
        import asyncio

        approved = repo.get_approved_pending_dispatch()
        if not approved:
            flash("No approved tasks waiting to dispatch. Approve tasks on Weekly Plan first.", "error")
            return redirect(url_for("plan_view"))

        results = asyncio.run(ExecutionService(repo).dispatch_approved_tasks())
        sent = sum(1 for r in results if r.get("status") == "sent")
        queued = sum(1 for r in results if r.get("status") == "queued")
        skipped = sum(1 for r in results if r.get("status") == "skipped")
        if settings.mcp_mode.lower() == "mock":
            flash(
                f"Mock dispatch: {sent} marked sent (no real email/LinkedIn — set SSEA_MCP_MODE=live). "
                f"Queued: {queued}, Skipped: {skipped}.",
                "success",
            )
        else:
            flash(f"Dispatched {sent} tasks. Queued: {queued}, Skipped: {skipped}.", "success")
        return redirect(url_for("plan_view"))

    @app.route("/strategy/<strategy_id>/activate", methods=["POST"])
    @requires_auth
    def activate_strategy(strategy_id: str):
        repo.update_strategy_status(strategy_id, "active")
        flash("Strategy activated.", "success")
        return redirect(url_for("strategy_view"))

    @app.route("/strategy/<strategy_id>/delete", methods=["POST"])
    @requires_auth
    def delete_strategy(strategy_id: str):
        strategy = repo.get_strategy(strategy_id)
        if not strategy:
            flash("Strategy not found.", "error")
            return redirect(url_for("strategy_view"))
        if repo.delete_strategy(strategy_id):
            flash(f"Deleted strategy for {strategy.get('product_name', 'product')}.", "success")
        else:
            flash("Could not delete strategy.", "error")
        return redirect(url_for("strategy_view"))

    @app.route("/adaptation/<rec_id>/<action>", methods=["POST"])
    @requires_auth
    def adaptation_action(rec_id: str, action: str):
        if action in {"accepted", "modified", "rejected"}:
            repo.update_adaptation_status(rec_id, action)
        return redirect(url_for("adaptation_view"))

    @app.route("/tasks/export.csv")
    @requires_auth
    def export_tasks_csv():
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=[
            "id", "plan_id", "type", "channel", "target_segment", "status",
            "approved_by_human", "sent_at", "created_at",
        ])
        writer.writeheader()
        for task in repo.list_tasks():
            writer.writerow({key: task.get(key) for key in writer.fieldnames})
        return app.response_class(output.getvalue(), mimetype="text/csv")

    @app.route("/api/run/planner", methods=["POST"])
    @requires_auth
    def run_planner():
        import asyncio

        if not repo.get_active_strategy():
            flash(
                "No active strategy. Go to Strategy → Activate a draft (or Generate Strategy first).",
                "error",
            )
            return redirect(url_for("strategy_view"))

        try:
            result = asyncio.run(PlannerAgent(repo).run())
            flash(
                f"Generated weekly plan with {result['task_count']} tasks (emails + LinkedIn + content).",
                "success",
            )
        except Exception as exc:  # noqa: BLE001
            flash(f"Plan generation failed: {exc}", "error")
        return redirect(url_for("plan_view"))

    @app.route("/api/run/monitor", methods=["POST"])
    @requires_auth
    def run_monitor():
        import asyncio

        asyncio.run(MonitorAgent(repo).run())
        return redirect(url_for("performance_view"))

    @app.route("/api/run/adaptation", methods=["POST"])
    @requires_auth
    def run_adaptation():
        AdaptationAgent(repo).run()
        return redirect(url_for("adaptation_view"))

    @app.route("/health")
    def health():
        return {"status": "ok", "dashboard": settings.dashboard_base_url}

    return app


app = create_app()


if __name__ == "__main__":
    settings = get_settings()
    app.run(host="0.0.0.0", port=settings.dashboard_port, debug=True)
