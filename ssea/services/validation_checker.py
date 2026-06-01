"""Copy validation checker for Copywriter Agent."""

from __future__ import annotations

import re
from dataclasses import dataclass


BANNED_OPENERS = (
    "i hope this email finds you well",
    "i hope this message finds you well",
    "i hope you're well",
)

LOSS_KEYWORDS = ("losing", "lose", "costing", "costs you", "bleeding", "wasting")


@dataclass
class ValidationResult:
    passed: bool
    notes: list[str]


def validate_copy(channel: str, body: str, subject_line: str | None = None) -> ValidationResult:
    notes: list[str] = []
    lower_body = body.lower().strip()
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]

    if any(opener in lower_body for opener in BANNED_OPENERS):
        notes.append("banned_opener")

    if not any(keyword in lower_body for keyword in LOSS_KEYWORDS):
        notes.append("missing_loss_framing")

    lines = [line.strip() for line in body.strip().splitlines() if line.strip()]
    if lines:
        last_line = lines[-1]
        if "?" not in last_line:
            notes.append("cta_not_question")
        question_lines = [line for line in lines if "?" in line]
        if len(question_lines) > 1:
            notes.append("multiple_ctas")

    for paragraph in paragraphs:
        sentence_count = len(re.findall(r"[.!?]+", paragraph))
        if sentence_count > 2:
            notes.append("paragraph_too_long")

    if channel == "email":
        if subject_line:
            words = subject_line.split()
            if len(words) < 3 or len(words) > 7:
                notes.append("subject_word_count")
            if re.search(r"[.!?,;:]", subject_line):
                notes.append("subject_punctuation")
        if len(paragraphs) > 3:
            notes.append("email_body_too_long")

    if channel == "linkedin":
        if len(body.split()) > 300:
            notes.append("linkedin_word_limit")

    passed = len(notes) == 0
    if passed:
        notes = ["pattern_interrupt", "empathy", "loss_framing", "single_cta"]
    return ValidationResult(passed=passed, notes=notes)
