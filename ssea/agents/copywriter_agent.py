"""Copywriter Agent with behavioural psychology + communication architecture."""

from __future__ import annotations

import json
import logging
from typing import Any

from ssea.config import get_settings
from ssea.database.repository import Repository
from ssea.services.llm_client import LLMClient
from ssea.services.system_prompt_builder import OUTREACH_CHANNELS, OUTREACH_TYPES, build_copywriter_prompt
from ssea.services.validation_checker import validate_copy

logger = logging.getLogger(__name__)


class CopywriterAgent:
    def __init__(self, repo: Repository | None = None):
        self.repo = repo or Repository()
        self.llm = LLMClient()
        self.settings = get_settings()

    def _uses_expert_llm(self, task: dict[str, Any]) -> bool:
        mode = self.settings.copywriter_mode.lower()
        if mode == "fast":
            return False
        if mode == "llm":
            return True
        # intelligent (default): psychology + communication expert for outreach emails/DMs
        channel = task.get("channel", "")
        task_type = task.get("type", "")
        if channel == "email" or task_type in ("cold_email", "follow_up", "qualification"):
            return True
        if channel == "linkedin" or task_type == "linkedin_dm":
            return True
        return False

    def generate_for_task(
        self,
        task: dict[str, Any],
        strategy: dict[str, Any],
        sequence_position: int = 1,
        icp_seniority: str = "senior executive",
    ) -> dict[str, Any]:
        system_prompt = build_copywriter_prompt(task, strategy, sequence_position, icp_seniority)
        result: dict[str, Any] = {}

        if self._uses_expert_llm(task):
            try:
                result = self.llm.complete_json(system_prompt, "Write the copy JSON now.")
            except Exception as exc:  # noqa: BLE001
                logger.warning("Copywriter LLM failed, using psychology-aware fallback: %s", exc)
                result = {}
        if not result:
            result = self._fallback_copy(task, strategy, sequence_position)

        body = result.get("body", "")
        subject_line = result.get("subject_line")
        validation = validate_copy(task["channel"], body, subject_line)

        if not validation.passed and self._uses_expert_llm(task):
            try:
                retry = self.llm.complete_json(
                    system_prompt,
                    "Your previous copy failed validation. Rewrite using behavioural psychology "
                    "and communication architecture rules. Return JSON only.",
                )
                if retry:
                    body = retry.get("body", body)
                    subject_line = retry.get("subject_line", subject_line)
                    validation = validate_copy(task["channel"], body, subject_line)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Copywriter retry failed: %s", exc)

        if not validation.passed:
            body, subject_line = self._apply_validation_fixes(task, body, subject_line, sequence_position)

        output = {
            "subject_line": subject_line,
            "body": body,
            "validation_passed": validation.passed,
            "validation_notes": json.dumps(
                validation.notes if validation.passed else validation.notes + ["expert_fallback_fix"]
            ),
        }
        self.repo.update_task_copy(
            task["id"],
            body,
            subject_line,
            output["validation_notes"],
        )
        return output

    def _fallback_copy(
        self,
        task: dict[str, Any],
        strategy: dict[str, Any],
        sequence_position: int,
    ) -> dict[str, Any]:
        """Psychology-compliant template when LLM is unavailable."""
        from ssea.services.system_prompt_builder import _pick_pain_point

        pain = _pick_pain_point(strategy, sequence_position)
        segment = task["target_segment"]
        loss = pain.get("loss_frame") or pain.get("pain") or "pipeline momentum every week"
        pain_text = pain.get("pain", "manual outreach breaking down")

        if sequence_position == 1:
            body = (
                f"Most {segment} firms are not short on leads — they are losing {loss}.\n\n"
                f"I keep seeing the same pattern: {pain_text}, and it compounds quietly.\n\n"
                "Is that showing up on your side too?"
            )
        elif sequence_position == 2:
            body = (
                f"You are likely still losing {loss} while the team is focused on delivery.\n\n"
                f"Quick question — is {pain_text} still the main bottleneck for you?"
            )
        elif sequence_position == 3:
            body = (
                f"Teams like yours typically lose {loss} before they fix {pain_text}.\n\n"
                "We have helped similar firms tighten this without adding headcount.\n\n"
                "Worth a 15-minute look this week?"
            )
        else:
            body = (
                f"I will assume timing is off if I do not hear back — no problem.\n\n"
                f"Before I close the loop: is {pain_text} still costing you {loss}?"
            )

        subject = None
        if task.get("channel") == "email":
            subject = "Billable hours leaking"

        return {
            "subject_line": subject,
            "body": body,
            "validation_passed": True,
            "validation_notes": "psychology_template_fallback",
        }

    @staticmethod
    def _apply_validation_fixes(
        task: dict[str, Any],
        body: str,
        subject_line: str | None,
        sequence_position: int,
    ) -> tuple[str, str | None]:
        lines = [line.strip() for line in body.strip().splitlines() if line.strip()]
        if lines and "?" not in lines[-1]:
            lines.append("Worth a quick look this week?")
        fixed_body = "\n\n".join(lines[:3]) if task.get("channel") == "email" else "\n\n".join(lines)
        fixed_subject = subject_line
        if task.get("channel") == "email" and not fixed_subject:
            fixed_subject = "Pipeline momentum slipping"
        return fixed_body, fixed_subject
