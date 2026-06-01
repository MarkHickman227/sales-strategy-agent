"""Data access layer for SSEA entities."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from ssea.config import get_settings
from ssea.database.db_init import get_connection


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True)


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = dict(row)
    for key in ("pain_points", "channels", "messaging_framework", "psychological_trigger_map", "tasks_json"):
        if key in data and isinstance(data[key], str):
            try:
                data[key] = json.loads(data[key])
            except json.JSONDecodeError:
                pass
    if "approved_by_human" in data:
        data["approved_by_human"] = bool(data["approved_by_human"])
    if "validation_passed" in data and data["validation_passed"] is not None:
        data["validation_passed"] = bool(data["validation_passed"])
    return data


class Repository:
    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path or get_settings().db_path

    def _conn(self) -> sqlite3.Connection:
        return get_connection(self.db_path)

    def log_audit(self, entity_type: str, entity_id: str, action: str, details: str | None = None) -> None:
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO audit_log (entity_type, entity_id, action, details) VALUES (?, ?, ?, ?)",
                (entity_type, entity_id, action, details),
            )
            conn.commit()

    def create_product(self, product: dict[str, Any]) -> dict[str, Any]:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO products (id, name, description, icp, pricing_tier, pricing_value, positioning)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    product["id"],
                    product["name"],
                    product["description"],
                    product["icp"],
                    product["pricing_tier"],
                    product["pricing_value"],
                    product["positioning"],
                ),
            )
            conn.commit()
        return product

    def list_products(self) -> list[dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM products ORDER BY created_at DESC").fetchall()
        return [_row_to_dict(row) for row in rows]

    def list_strategies(self, status: str | None = None) -> list[dict[str, Any]]:
        query = """
            SELECT s.*, p.name AS product_name
            FROM strategies s
            JOIN products p ON p.id = s.product_id
        """
        params: list[Any] = []
        if status:
            query += " WHERE s.status = ?"
            params.append(status)
        query += " ORDER BY s.created_at DESC"
        with self._conn() as conn:
            rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(row) for row in rows]

    def get_product(self, product_id: str) -> dict[str, Any] | None:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        return _row_to_dict(row)

    def create_strategy(self, strategy: dict[str, Any]) -> dict[str, Any]:
        with self._conn() as conn:
            if strategy.get("status") == "active":
                conn.execute(
                    "UPDATE strategies SET status = 'archived' WHERE product_id = ? AND status = 'active'",
                    (strategy["product_id"],),
                )
            conn.execute(
                """
                INSERT INTO strategies (
                    id, product_id, status, pain_points, channels, messaging_framework,
                    psychological_trigger_map, research_summary, last_reviewed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    strategy["id"],
                    strategy["product_id"],
                    strategy.get("status", "draft"),
                    _json(strategy.get("pain_points", [])),
                    _json(strategy.get("channels", [])),
                    _json(strategy.get("messaging_framework", {})),
                    _json(strategy.get("psychological_trigger_map", {})),
                    strategy.get("research_summary"),
                    strategy.get("last_reviewed_at"),
                ),
            )
            conn.commit()
        self.log_audit("strategy", strategy["id"], "created")
        return strategy

    def get_active_strategy(self) -> dict[str, Any] | None:
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT s.*, p.name AS product_name
                FROM strategies s
                JOIN products p ON p.id = s.product_id
                WHERE s.status = 'active'
                ORDER BY s.created_at DESC
                LIMIT 1
                """
            ).fetchone()
        return _row_to_dict(row)

    def get_strategy(self, strategy_id: str) -> dict[str, Any] | None:
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT s.*, p.name AS product_name
                FROM strategies s
                JOIN products p ON p.id = s.product_id
                WHERE s.id = ?
                """,
                (strategy_id,),
            ).fetchone()
        return _row_to_dict(row)

    def update_strategy_status(self, strategy_id: str, status: str) -> None:
        with self._conn() as conn:
            strategy = conn.execute("SELECT product_id FROM strategies WHERE id = ?", (strategy_id,)).fetchone()
            if strategy and status == "active":
                conn.execute(
                    "UPDATE strategies SET status = 'archived' WHERE product_id = ? AND id != ? AND status = 'active'",
                    (strategy["product_id"], strategy_id),
                )
            conn.execute(
                "UPDATE strategies SET status = ?, last_reviewed_at = ? WHERE id = ?",
                (status, datetime.utcnow().isoformat(), strategy_id),
            )
            conn.commit()
        self.log_audit("strategy", strategy_id, f"status_{status}")

    def delete_strategy(self, strategy_id: str) -> bool:
        with self._conn() as conn:
            cursor = conn.execute("DELETE FROM strategies WHERE id = ?", (strategy_id,))
            conn.commit()
            deleted = cursor.rowcount > 0
        if deleted:
            self.log_audit("strategy", strategy_id, "deleted")
        return deleted

    def create_tactical_plan(self, plan: dict[str, Any]) -> dict[str, Any]:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO tactical_plans (id, strategy_id, week_commencing, tasks_json, status)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    plan["id"],
                    plan["strategy_id"],
                    plan["week_commencing"],
                    _json(plan.get("tasks_json", [])),
                    plan.get("status", "planned"),
                ),
            )
            conn.commit()
        return plan

    def get_latest_plan(self) -> dict[str, Any] | None:
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT tp.*
                FROM tactical_plans tp
                WHERE EXISTS (SELECT 1 FROM tasks t WHERE t.plan_id = tp.id)
                ORDER BY tp.week_commencing DESC, tp.created_at DESC
                LIMIT 1
                """
            ).fetchone()
            if row is None:
                row = conn.execute(
                    "SELECT * FROM tactical_plans ORDER BY week_commencing DESC, created_at DESC LIMIT 1"
                ).fetchone()
        return _row_to_dict(row)

    def create_task(self, task: dict[str, Any]) -> dict[str, Any]:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO tasks (
                    id, plan_id, type, channel, target_segment, subject_line, copy, status,
                    approved_by_human, validation_passed, validation_notes, sequence_position, lead_email
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task["id"],
                    task["plan_id"],
                    task["type"],
                    task["channel"],
                    task["target_segment"],
                    task.get("subject_line"),
                    task.get("copy", ""),
                    task.get("status", "pending"),
                    int(task.get("approved_by_human", False)),
                    None if task.get("validation_passed") is None else int(task["validation_passed"]),
                    task.get("validation_notes"),
                    task.get("sequence_position", 1),
                    task.get("lead_email"),
                ),
            )
            conn.commit()
        return task

    def list_tasks(self, plan_id: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM tasks"
        params: list[Any] = []
        clauses = []
        if plan_id:
            clauses.append("plan_id = ?")
            params.append(plan_id)
        if status:
            clauses.append("status = ?")
            params.append(status)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY created_at ASC"
        with self._conn() as conn:
            rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(row) for row in rows]

    def get_task(self, task_id: str) -> dict[str, Any] | None:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)

    def approve_task(self, task_id: str) -> None:
        now = datetime.utcnow().isoformat()
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET approved_by_human = 1, status = 'approved', approved_at = ?, scheduled_at = ?
                WHERE id = ?
                """,
                (now, now, task_id),
            )
            conn.commit()
        self.log_audit("task", task_id, "approved")

    def reject_task(self, task_id: str, note: str) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET approved_by_human = 0, status = 'rejected', rejection_note = ?
                WHERE id = ?
                """,
                (note, task_id),
            )
            conn.commit()
        self.log_audit("task", task_id, "rejected", note)

    def mark_task_sent(self, task_id: str) -> None:
        now = datetime.utcnow().isoformat()
        with self._conn() as conn:
            conn.execute(
                "UPDATE tasks SET status = 'sent', sent_at = ? WHERE id = ?",
                (now, task_id),
            )
            conn.commit()

    def mark_task_bounced(self, task_id: str) -> None:
        with self._conn() as conn:
            conn.execute("UPDATE tasks SET status = 'bounced' WHERE id = ?", (task_id,))
            conn.commit()

    def update_task_copy(self, task_id: str, copy: str, subject_line: str | None, validation_notes: str) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET copy = ?, subject_line = ?, validation_passed = 1, validation_notes = ?, status = 'pending'
                WHERE id = ?
                """,
                (copy, subject_line, validation_notes, task_id),
            )
            conn.commit()

    def count_sent_today(self, channel: str) -> int:
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT COUNT(*) AS count
                FROM tasks
                WHERE channel = ? AND status = 'sent' AND date(sent_at) = date('now')
                """,
                (channel,),
            ).fetchone()
        return int(row["count"]) if row else 0

    def get_approved_pending_dispatch(self) -> list[dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                """
                SELECT * FROM tasks
                WHERE approved_by_human = 1 AND status = 'approved'
                ORDER BY scheduled_at ASC
                """
            ).fetchall()
        return [_row_to_dict(row) for row in rows]

    def lead_contacted_within_days(self, lead_email: str | None, days: int = 14) -> bool:
        if not lead_email:
            return False
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT COUNT(*) AS count
                FROM tasks
                WHERE lead_email = ?
                  AND status IN ('sent', 'replied')
                  AND sent_at IS NOT NULL
                  AND datetime(sent_at) >= datetime('now', ?)
                """,
                (lead_email, f"-{days} days"),
            ).fetchone()
        return bool(row and row["count"] > 0)

    def list_reply_events(
        self,
        limit: int = 100,
        classification: str | None = None,
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM reply_events"
        params: list[Any] = []
        if classification:
            query += " WHERE classification = ?"
            params.append(classification)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._conn() as conn:
            rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(row) for row in rows]

    def update_reply_classification(self, event_id: str, classification: str) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE reply_events
                SET classification = ?, classified_by = 'human', classified_at = datetime('now')
                WHERE id = ?
                """,
                (classification, event_id),
            )
            conn.commit()

    def create_performance_metric(self, metric: dict[str, Any]) -> dict[str, Any]:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO performance_metrics (
                    id, plan_id, week_commencing, emails_sent, open_rate, reply_rate,
                    meetings_booked, close_rate, revenue_pipeline
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    metric["id"],
                    metric["plan_id"],
                    metric["week_commencing"],
                    metric.get("emails_sent", 0),
                    metric.get("open_rate", 0.0),
                    metric.get("reply_rate", 0.0),
                    metric.get("meetings_booked", 0),
                    metric.get("close_rate", 0.0),
                    metric.get("revenue_pipeline", 0.0),
                ),
            )
            conn.commit()
        return metric

    def list_performance_metrics(self, limit: int = 8) -> list[dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM performance_metrics ORDER BY week_commencing DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [_row_to_dict(row) for row in rows]

    def get_latest_performance_metric(self) -> dict[str, Any] | None:
        metrics = self.list_performance_metrics(limit=1)
        return metrics[0] if metrics else None

    def create_reply_event(self, event: dict[str, Any]) -> dict[str, Any]:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO reply_events (
                    id, task_id, channel, raw_reply, classification, classified_by, actioned
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event["id"],
                    event["task_id"],
                    event["channel"],
                    event["raw_reply"],
                    event["classification"],
                    event.get("classified_by", "monitor_agent"),
                    int(event.get("actioned", False)),
                ),
            )
            conn.commit()
        return event

    def suppress_lead(self, lead_email: str, reason: str) -> None:
        with self._conn() as conn:
            existing = conn.execute(
                "SELECT id FROM lead_enrichment WHERE lead_email = ?",
                (lead_email,),
            ).fetchone()
            if existing:
                conn.execute(
                    """
                    UPDATE lead_enrichment
                    SET suppressed = 1, suppression_reason = ?
                    WHERE lead_email = ?
                    """,
                    (reason, lead_email),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO lead_enrichment (id, lead_email, suppressed, suppression_reason, source)
                    VALUES (?, ?, 1, ?, 'manual')
                    """,
                    (str(uuid.uuid4()), lead_email, reason),
                )
            conn.commit()

    def is_lead_suppressed(self, lead_email: str | None) -> bool:
        if not lead_email:
            return False
        with self._conn() as conn:
            row = conn.execute(
                "SELECT suppressed FROM lead_enrichment WHERE lead_email = ?",
                (lead_email,),
            ).fetchone()
        return bool(row and row["suppressed"])

    def create_adaptation_recommendation(self, rec: dict[str, Any]) -> dict[str, Any]:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO adaptation_recommendations (
                    id, strategy_id, failure_type, diagnosis, specific_fix, rewrite_instruction, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["id"],
                    rec["strategy_id"],
                    rec["failure_type"],
                    rec["diagnosis"],
                    rec["specific_fix"],
                    rec["rewrite_instruction"],
                    rec.get("status", "pending"),
                ),
            )
            conn.commit()
        return rec

    def list_adaptation_recommendations(self, status: str | None = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM adaptation_recommendations"
        params: list[Any] = []
        if status:
            query += " WHERE status = ?"
            params.append(status)
        query += " ORDER BY created_at DESC"
        with self._conn() as conn:
            rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(row) for row in rows]

    def update_adaptation_status(self, recommendation_id: str, status: str) -> None:
        with self._conn() as conn:
            conn.execute(
                "UPDATE adaptation_recommendations SET status = ? WHERE id = ?",
                (status, recommendation_id),
            )
            conn.commit()

    def log_notification(self, notification_type: str, payload: dict[str, Any], delivered: bool, error: str | None = None) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO notification_log (notification_type, payload, delivered, error_message)
                VALUES (?, ?, ?, ?)
                """,
                (notification_type, _json(payload), int(delivered), error),
            )
            conn.commit()
