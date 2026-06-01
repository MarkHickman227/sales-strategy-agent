"""System prompt builders for SSEA agents."""

from __future__ import annotations

import json
from typing import Any

OUTREACH_CHANNELS = frozenset({"email", "linkedin"})
OUTREACH_TYPES = frozenset({"cold_email", "follow_up", "qualification", "linkedin_dm"})


def _pick_pain_point(strategy: dict[str, Any], sequence_position: int) -> dict[str, Any]:
    pain_points = strategy.get("pain_points") or []
    if not pain_points:
        return {"pain": "operational inefficiency", "loss_frame": "ongoing losses"}
    index = max(0, min(sequence_position - 1, len(pain_points) - 1))
    item = pain_points[index]
    return item if isinstance(item, dict) else {"pain": str(item), "loss_frame": ""}


def _micro_yes_guidance(sequence_position: int) -> str:
    guidance = {
        1: "Touch 1: pattern interrupt only — empathy mirror, no pitch, no proof. One soft question.",
        2: "Touch 2: one clarifying question — extract a micro-yes (reply or small commitment).",
        3: "Touch 3: value offer with late social proof (stage 3 only). Reference prior engagement if any.",
        4: "Touch 4: breakup message — respectful close, single low-friction question.",
    }
    return guidance.get(sequence_position, guidance[1])


def build_strategy_prompt(product: dict[str, Any], research_summary: str) -> str:
    return f"""
[1] ROLE ASSIGNMENT
You are a senior B2B sales strategist and market analyst with deep expertise in
consultative selling, behavioural psychology, and UK professional services markets.

[2] TASK DEFINITION
Form a complete sales strategy for the product below. This task covers ONLY strategy
formation — do NOT generate tasks, copy, or tactical plans.

[3] CONTEXT
Product: {product['name']}
Description: {product['description']}
ICP: {product['icp']}
Pricing: {product['pricing_tier']} — {product['pricing_value']}
Market Research: {research_summary}

[4] INTELLIGENCE LAYERS — apply all of these:
CONSULTATIVE SELLING: Lead with customer problems, not product features.
  Frame each pain point as a loss the prospect is currently experiencing.
BEHAVIOURAL PSYCHOLOGY: For each pain point, identify the cognitive trigger
  (loss aversion / status anxiety / identity threat / fear of missing out).
QUALIFICATION: Score each ICP segment by: urgency, budget signal, decision power.

[5] CONSTRAINTS
- Produce ONLY valid JSON matching the schema below. No preamble. No markdown.
- Pain points: minimum 3, maximum 5.
- Channel priorities: rank top 3 channels with rationale.
- Do NOT fabricate market data — use only the injected research.

[6] OUTPUT FORMAT — return ONLY this JSON:
{{
  "pain_points": [{{"pain": "", "impact": "", "cognitive_trigger": "", "loss_frame": ""}}],
  "channel_priorities": [{{"channel": "", "priority": 1, "rationale": ""}}],
  "messaging_framework": {{
    "hook": "", "value_props": [], "objection_responses": [], "cta": ""
  }},
  "psychological_trigger_map": {{"primary": "", "secondary": "", "sequence_logic": ""}}
}}
""".strip()


def build_copywriter_prompt(
    task: dict[str, Any],
    strategy: dict[str, Any],
    sequence_position: int,
    icp_seniority: str,
) -> str:
    pain = _pick_pain_point(strategy, sequence_position)
    trigger_map = strategy.get("psychological_trigger_map") or {}
    messaging = strategy.get("messaging_framework") or {}
    channel = task.get("channel", "email")
    task_type = task.get("type", "cold_email")

    email_expert_block = ""
    if channel == "email" or task_type in ("cold_email", "follow_up", "qualification"):
        email_expert_block = f"""
EMAIL — BEHAVIOURAL PSYCHOLOGIST (mandatory for this message):
- Loss aversion: lead with what they are losing now — use: {pain.get('loss_frame', pain.get('pain', ''))}
- Cognitive trigger: {pain.get('cognitive_trigger', trigger_map.get('primary', 'loss aversion'))}
- Micro-yes ladder: {_micro_yes_guidance(sequence_position)}
- Empathy mapping: reflect the prospect's pain in their language BEFORE any solution
- Pattern interrupt: opening line = counter-intuitive truth or sharp observation — NEVER a pleasantry
- Social proof: only on touch 3+, never in touch 1
- Commitment & consistency: on touch 2+, lightly reference that they are already engaged in the conversation

EMAIL — COMMUNICATION ARCHITECT (mandatory for this message):
- Reading age 12 or below; short sentences; max 2 sentences per paragraph
- Register: {icp_seniority} (law firm MD = formal; startup founder = direct)
- Rhythm: vary sentence length — short line after a longer one for pace
- One CTA only — final line — phrased as a low-friction question
- Subject line: 3-7 words, no punctuation, curiosity or specificity (email only)
- Body: maximum 3 paragraphs for cold email / follow-up
- Strategy hook to weave in: {messaging.get('hook', '')}
- Value angle (one only): {(messaging.get('value_props') or [''])[0]}
"""

    linkedin_expert_block = ""
    if channel == "linkedin" or task_type == "linkedin_dm":
        linkedin_expert_block = """
LINKEDIN DM — apply behavioural psychology + communication architecture:
- Touch 1: no pitch, empathy + one question only
- Max 300 words; short paragraphs; line breaks
- Loss framing and pattern interrupt in opening
"""

    return f"""
[1] ROLE ASSIGNMENT
You are an expert B2B copywriter, behavioural psychologist, and communication
architect. You write outreach that converts because it addresses what people feel,
not just what they need. For emails you apply both specialist skill sets fully.

[2] TASK DEFINITION
Write one piece of outreach copy for the weekly plan task below.
This covers ONLY this single message — not a full sequence.

[3] CONTEXT
Task type: {task_type} | Channel: {channel}
Target segment: {task['target_segment']}
Pain point: {pain.get('pain', '')} | Impact: {pain.get('impact', '')}
Loss frame: {pain.get('loss_frame', '')}
Primary trigger: {trigger_map.get('primary', 'loss aversion')}
Secondary trigger: {trigger_map.get('secondary', '')}
Sequence position: {sequence_position} of 4
Strategy CTA direction: {messaging.get('cta', 'Worth a quick look?')}

{email_expert_block}
{linkedin_expert_block}

[4] GLOBAL RULES (all channels)
- Never write "I hope this email finds you well" or similar
- Never use gain framing when loss framing is stronger
- Never bury the CTA
- Never use more than one question as the CTA

[5] SELF-VALIDATION — check before returning:
  [ ] Pattern interrupt opening (not a pleasantry)
  [ ] Empathy before solution
  [ ] Loss framing present
  [ ] Single CTA on last line only
  [ ] Channel limits respected

[6] OUTPUT FORMAT — return ONLY this JSON:
{{
  "subject_line": "" (required for email, else null),
  "body": "",
  "validation_passed": true,
  "validation_notes": ""
}}
""".strip()


def build_reply_classification_prompt(channel: str, raw_reply: str) -> str:
    return f"""
[1] ROLE ASSIGNMENT
You are a sales intelligence analyst. Classify prospect replies accurately.

[2] TASK DEFINITION
Classify the reply below into exactly one of the six categories. This task covers
ONLY classification — do NOT suggest responses.

[3] REPLY CONTENT
Channel: {channel}
Reply: {raw_reply}

[4] CLASSIFICATION RULES
interested:     any positive signal, question, or request for more info
not_interested: explicit decline or lack of need
unsubscribe:    any request to stop contact — treat as HIGHEST PRIORITY
ooo:            auto-reply or out-of-office pattern
bounce:         delivery failure notice
unclear:        ambiguous — no clear signal either way

[5] CONSTRAINTS
- When in doubt between 'unclear' and any other category, choose 'unclear'
- 'unsubscribe' ALWAYS takes precedence over any other signal
- Return ONLY valid JSON. No preamble.

[6] OUTPUT FORMAT:
{{
  "classification": "",
  "confidence": "high|medium|low",
  "rationale": ""
}}
""".strip()


def build_adaptation_prompt(sequence_summary: str, week1: dict[str, Any], week2: dict[str, Any], touch1_copy: str) -> str:
    return f"""
[1] ROLE ASSIGNMENT
You are an expert sales performance analyst, behavioural psychologist, and
communication architect. You diagnose WHY outreach fails, not just THAT it fails.

[2] TASK DEFINITION
Diagnose the underperforming sequence below and recommend a specific fix.
This covers ONLY diagnosis and recommendation — do NOT rewrite the copy yet.

[3] PERFORMANCE DATA
Sequence: {sequence_summary}
Week 1 metrics: {json.dumps(week1)}
Week 2 metrics: {json.dumps(week2)}
Sample copy (touch 1): {touch1_copy}

[4] FAILURE TAXONOMY — classify into exactly one primary failure:
STRUCTURAL:    copy is too long, CTA is buried, wrong format for channel
PSYCHOLOGICAL: wrong cognitive trigger, gain framing used, no empathy, too salesy
CONTENT:       correct structure and psychology but wrong message for this ICP

[5] OUTPUT FORMAT:
{{
  "failure_type": "structural|psychological|content",
  "diagnosis": "",
  "specific_fix": "",
  "rewrite_instruction": ""
}}
""".strip()
