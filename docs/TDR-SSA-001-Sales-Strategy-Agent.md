# AVALON CREATIVE LTD
## Technical Design Record
### Sales Strategy & Execution Agent
**TDR-SSA-001 | v1.0 | May 2026**

| Field | Detail |
|---|---|
| TDR ID | TDR-SSA-001 |
| Related PRD | PRD-SSA-001 v2.0 |
| Version | 1.0 |
| Status | Draft |
| Author | Mark Hickman / Avalon Creative Ltd |
| Date | May 2026 |
| Classification | Confidential |

---

## Section 1 — Purpose & Scope

### 1.1 Objective

This TDR defines the atomic build tasks required to implement the Sales Strategy & Execution Agent (SSEA) as specified in PRD-SSA-001 v2.0. It provides AI coding agents (Cursor, Claude Code, Windsurf) with unambiguous task definitions, prompt templates, acceptance criteria, and human review checkpoints. Each task covers exactly one logical unit of work.

### 1.2 In Scope

- SQLite database schema and migration scripts
- Strategy Agent — LangGraph with Perplexity MCP research call
- Planner Agent — weekly task queue generation with channel-switching logic
- Copywriter Agent — copy generation with 9-layer intelligence system prompt + self-validation
- Execution Agent — n8n workflow for Gmail MCP + LinkedIn MCP dispatch
- Monitor Agent — Gmail MCP + LinkedIn MCP reply ingestion + ReplyEvent classification
- Adaptation Agent — structural / psychological / content failure diagnosis + rewrite logic
- Flask dashboard — strategy overview, weekly plan HITL, performance charts, adaptation view, task log
- Telegram notification integration via Ava bot (@Mark227AI_bot, Chat ID: 7859954078)
- MCP integration layer — Gmail, Google Calendar, Google Drive, n8n, LinkedIn, Perplexity

### 1.3 Out of Scope

- Multi-user authentication — single operator only
- Apollo / Hunter MCP enrichment — schema ready, implementation deferred to v2
- Calendly MCP — Google Calendar covers MVP
- CRM integration — SQLite + Drive covers MVP
- Parallel A/B testing — sequential adaptation only in MVP

---

## Section 2 — Architecture & Tech Stack

| Component | Technology | Version | Notes |
|---|---|---|---|
| Agent Framework | LangGraph (Python) | 0.2.x — verify latest stable | Stateful agents, conditional branching, HITL |
| LLM | Anthropic Claude | claude-sonnet-4-20250514 | Primary LLM for all agents |
| Orchestrator | n8n (self-hosted) | Latest stable | markhickman227.app.n8n.cloud |
| Database | SQLite | 3.x | /root/ssea/ssea.db on VPS |
| Web Framework | Flask | 3.x | Dashboard — port 5063 |
| MCP Client | Python MCP SDK | 1.x — verify latest stable | Used by LangGraph agents |
| Gmail MCP | Google Gmail MCP | v1 | gmailmcp.googleapis.com/mcp/v1 |
| Calendar MCP | Google Calendar MCP | v1 | calendarmcp.googleapis.com/mcp/v1 |
| Drive MCP | Google Drive MCP | v1 | drivemcp.googleapis.com/mcp/v1 |
| LinkedIn MCP | Hosted LinkedIn MCP | pulsemcp.com | 25 tools — profiles, messages, search, inbox |
| Research MCP | Perplexity MCP | Latest stable | Live market research |
| n8n MCP | n8n MCP server | Latest stable | markhickman227.app.n8n.cloud/settings/api |
| Telegram | python-telegram-bot | 20.x | Chat ID: 7859954078 |
| Hosting | Avalon VPS | Ubuntu 24.04 | IP: 168.231.114.133 — Caddy reverse proxy |
| Reverse Proxy | Caddy | Latest stable | Check /etc/caddy/Caddyfile before adding blocks |
| Python | Python | 3.11+ | All agent and Flask code |
| Dependency Manager | pip | Latest | Use --break-system-packages on VPS |

---

## Section 3 — Task Breakdown

> **Framework rule:** No single AI task may cover more than one logical unit of work. Each task must be given its own prompt from Section 5. Complexity: Low = <2h, Medium = 2-4h, High = 4-8h.

---

### TASK-01: Database Schema & Migration

**Scope:** Create the SQLite database schema for all seven entities: Product, Strategy, TacticalPlan, Task, PerformanceMetric, ReplyEvent, LeadEnrichment. Produce migration script and seed data.

**Inputs:** PRD-SSA-001 v2.0 data model (Sections 3–4)

**Outputs:** `ssea_schema.sql`, `db_init.py`, `seed_test_data.py` (2 products, 1 strategy, 5 tasks)

**AI Fault Risk:** Fault 1 (hallucinated column types), Fault 5 (missing constraints)

**Complexity:** Low

---

### TASK-02: MCP Client Wrapper

**Scope:** Build a Python MCP client wrapper module (`mcp_client.py`) providing clean async functions for all six MCP servers: Gmail (read inbox, send email), Google Calendar (check availability, create event), Google Drive (read file, write file), LinkedIn (read inbox, send DM, post content), Perplexity (research query), n8n (trigger workflow).

**Inputs:** MCP SDK documentation; MCP server URLs from PRD Section 3.1; Anthropic API key from `/root/.openclaw/agents/main/agent/auth-profiles.json`

**Outputs:** `mcp_client.py` with one async function per MCP action; error handling for unavailable MCPs; fallback logging

**AI Fault Risk:** Fault 3 (credential exposure), Fault 1 (hallucinated MCP tool names)

**Complexity:** High

---

### TASK-03: Strategy Agent

**Scope:** Implement the Strategy Agent as a LangGraph stateful graph. Accepts product input, calls Perplexity MCP for market research, calls Claude to generate pain points / channel priorities / messaging framework / psychological trigger mapping, persists Strategy record with status=draft, sends Telegram notification.

**Inputs:** TASK-01 (schema), TASK-02 (MCP wrapper), PRD Section 2 (9 intelligence layers), PRD Section 6.1 (system prompt structure)

**Outputs:** `strategy_agent.py`; system prompt with all 8 sections; JSON schema for strategy output; Telegram notification call

**AI Fault Risk:** Fault 1 (hallucinated pain points), Fault 2 (shallow ICP analysis), Fault 4 (large prompt latency)

**Complexity:** High

---

### TASK-04: Copywriter Agent with Intelligence Layers

**Scope:** Implement the Copywriter Agent as a LangGraph graph. Accepts a Task record, generates copy using the 9-layer system prompt (including Behavioural Psychology and Communication Architecture sections), runs self-validation pass, returns validated copy or rewrites and retries once.

**Inputs:** TASK-01 (schema), PRD Section 2 (intelligence layer detail), PRD Section 6.1 (system prompt structure)

**Outputs:** `copywriter_agent.py`; `system_prompt_builder.py`; `validation_checker.py` (checks: pattern interrupt, empathy before solution, single CTA, loss framing); copy stored to Task.copy

**AI Fault Risk:** Fault 1 (generic non-personalised copy), Fault 2 (wrong channel grammar), Fault 6 (inconsistent tone)

**Complexity:** High

---

### TASK-05: Planner Agent

**Scope:** Implement the Planner Agent as a LangGraph graph triggered by cron (Monday 07:00 UTC via n8n). Reads active Strategy and last week's PerformanceMetric, generates weekly TacticalPlan with 10-20 email tasks, 5-10 LinkedIn tasks, 2-3 content tasks. Applies channel-switching logic. Calls Copywriter Agent per task. Persists TacticalPlan and Task records. Sends Telegram summary.

**Inputs:** TASK-01 (schema), TASK-03 (Strategy Agent output), TASK-04 (Copywriter Agent), PRD Section 5 (US-002 AC)

**Outputs:** `planner_agent.py`; `channel_switcher.py`; Telegram notification with plan summary and dashboard link

**AI Fault Risk:** Fault 4 (too many tasks causing latency), Fault 5 (incomplete sequence logic)

**Complexity:** High

---

### TASK-06: Execution Agent (n8n workflow)

**Scope:** Build n8n workflow that: watches for Task records with approved_by_human=true and status=pending; routes email tasks to Gmail MCP; routes LinkedIn DM tasks to LinkedIn MCP; routes content tasks to LinkedIn MCP post; enforces rate limits (50 emails/day, 20 DMs/day); updates Task.status on success; handles retries and bounces; notifies Mark on failure.

**Inputs:** TASK-01 (schema), TASK-02 (MCP wrapper), existing DM Campaign Engine n8n workflow for reference

**Outputs:** `execution_workflow.json` (n8n export); `rate_limiter.py`; `retry_handler.py`

**AI Fault Risk:** Fault 3 (sending without HITL approval — must be impossible), Fault 5 (missing retry logic)

**Complexity:** Medium

---

### TASK-07: Monitor Agent

**Scope:** Implement the Monitor Agent as a LangGraph graph triggered by cron (Friday 17:00 UTC). Reads Gmail MCP and LinkedIn MCP inboxes for replies. Classifies each reply into 6 categories. Creates ReplyEvent records. Triggers Telegram alert for Interested replies within 15 minutes. Suppresses Unsubscribe leads immediately. Calculates weekly PerformanceMetric. Writes report to Google Drive MCP. Creates Google Calendar event.

**Inputs:** TASK-01 (schema), TASK-02 (MCP wrapper), PRD Section 3.3 (reply classification logic)

**Outputs:** `monitor_agent.py`; `reply_classifier.py`; `suppression_handler.py`; `performance_calculator.py`; Drive report template

**AI Fault Risk:** Fault 1 (misclassifying replies), Fault 5 (missing unsubscribe handling — compliance risk)

**Complexity:** High

---

### TASK-08: Adaptation Agent

**Scope:** Implement the Adaptation Agent called by Monitor Agent after metrics are written. Reads 4 weeks of Drive performance reports. Diagnoses underperforming sequences using three-layer failure model (structural / psychological / content). Generates specific rewrites or channel rebalancing recommendations. Presents to Mark via dashboard. On confirmation, feeds into next Planner Agent run.

**Inputs:** TASK-01 (schema), TASK-02 (MCP wrapper), TASK-07 (Monitor Agent output), PRD Sections 2.1-2.2

**Outputs:** `adaptation_agent.py`; `failure_classifier.py`; `rewrite_generator.py`; recommendations stored in DB for dashboard

**AI Fault Risk:** Fault 1 (fabricating performance data), Fault 2 (shallow failure diagnosis)

**Complexity:** High

---

### TASK-09: Flask Dashboard

**Scope:** Build Flask dashboard on port 5063 with five views: Strategy Overview, Weekly Plan (HITL approval), Performance charts, Adaptation Recommendations, Task Log. HTTP Basic Auth. Caddyfile entry for ssea.avaloncreativeltd.com.

**Inputs:** TASK-01 (schema), PRD Section 8 (dashboard spec), existing Avalon dashboard patterns (ports 5055, 5061)

**Outputs:** `app.py`; `templates/` (Jinja2); `static/charts.js`; Basic Auth middleware; Caddyfile entry

**AI Fault Risk:** Fault 3 (no auth on HITL endpoint — must be impossible), Fault 6 (inconsistent UI patterns)

**Complexity:** Medium

---

### TASK-10: Telegram Notification Integration

**Scope:** Build Telegram notification module with four notification types: Strategy draft ready; Weekly plan ready with summary and dashboard link; Interested reply detected (< 15 min SLA); Execution failure alert. Integrates with Ava bot. All notifications include deep-link to relevant dashboard view.

**Inputs:** TASK-09 (dashboard URL structure), existing Ava bot token from `/root/.openclaw/agents/main/agent/auth-profiles.json`

**Outputs:** `telegram_notifier.py`; four notification templates; tested against real bot

**AI Fault Risk:** Fault 5 (silent failure when Telegram API is down)

**Complexity:** Low

---

## Section 4 — AI Fault Risk Register

| Task | Primary Fault Risk | Mitigation |
|---|---|---|
| TASK-01 | Fault 1 — Hallucinated column types or missing FK constraints | Review schema SQL against PRD data model table by table before running migration |
| TASK-02 | Fault 3 — Credential exposure in MCP client code | Audit: no hardcoded keys, all auth via env vars; run Snyk scan |
| TASK-02 | Fault 1 — Hallucinated MCP tool names | Validate every tool name against MCP server documentation before integration test |
| TASK-03 | Fault 1 — Hallucinated pain points or market data | All research from Perplexity MCP only — no LLM fabrication; validate JSON schema |
| TASK-03 | Fault 4 — Large prompt causing latency | Benchmark strategy generation time; enforce 30-second timeout with graceful failure |
| TASK-04 | Fault 2 — Wrong channel grammar applied | Unit test copywriter with channel-specific validation per channel |
| TASK-04 | Fault 6 — Inconsistent tone across sequence | Run all 4 sequence messages through communication architecture checker |
| TASK-05 | Fault 5 — Channel switch not triggered at touch 3 | Integration test: verify channel switch for every generated sequence |
| TASK-06 | Fault 3 — Email dispatched without HITL approval | Integration test: assert approved_by_human=false CANNOT trigger execution |
| TASK-07 | Fault 1 — Interested reply misclassified | Test classifier against 50 labelled reply samples; minimum 90% accuracy required |
| TASK-07 | Fault 5 — Unsubscribe not suppressed immediately | Integration test: Unsubscribe reply must block all further outreach within 60 seconds |
| TASK-08 | Fault 1 — Fabricated performance trends | All trend data from Drive reports only; validate source on every read |
| TASK-09 | Fault 3 — HITL approval endpoint accessible without auth | Penetration test: confirm 401 on all approval endpoints without valid Basic Auth |
| TASK-10 | Fault 5 — Silent failure when Telegram API is down | All notification calls wrapped in try/catch with DB-logged fallback |

---

## Section 5 — Prompt Templates

> Paste these verbatim into the relevant agent. Sections marked [INJECT] are populated at runtime.

---

### TASK-03 — Strategy Agent System Prompt

```
[1] ROLE ASSIGNMENT
You are a senior B2B sales strategist and market analyst with deep expertise in
consultative selling, behavioural psychology, and UK professional services markets.

[2] TASK DEFINITION
Form a complete sales strategy for the product below. This task covers ONLY strategy
formation — do NOT generate tasks, copy, or tactical plans.

[3] CONTEXT
Product: [INJECT: product.name]
Description: [INJECT: product.description]
ICP: [INJECT: product.icp]
Pricing: [INJECT: product.pricing_tier] — [INJECT: product.pricing_value]
Market Research: [INJECT: perplexity_research_summary]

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
{
  "pain_points": [{"pain": "", "impact": "", "cognitive_trigger": "", "loss_frame": ""}],
  "channel_priorities": [{"channel": "", "priority": 1, "rationale": ""}],
  "messaging_framework": {
    "hook": "", "value_props": [], "objection_responses": [], "cta": ""
  },
  "psychological_trigger_map": {"primary": "", "secondary": "", "sequence_logic": ""}
}
```

---

### TASK-04 — Copywriter Agent System Prompt

```
[1] ROLE ASSIGNMENT
You are an expert B2B copywriter, behavioural psychologist, and communication
architect. You write outreach copy that converts because it addresses what people
feel, not just what they need.

[2] TASK DEFINITION
Write one piece of outreach copy for the task below. This task covers ONLY copy
generation for this single task — do NOT write sequences or variations.

[3] CONTEXT
Task type: [INJECT: task.type] | Channel: [INJECT: task.channel]
Target segment: [INJECT: task.target_segment]
Strategy pain point: [INJECT: strategy.pain_points[relevant]]
Psychological trigger: [INJECT: strategy.psychological_trigger_map.primary]
Sequence position: [INJECT: sequence_position] of 4

[4] INTELLIGENCE LAYERS — enforce all of these:
BEHAVIOURAL PSYCHOLOGY:
  - Use loss framing, not gain framing ('you are losing X' not 'you could gain X')
  - Position [INJECT: sequence_position]: apply micro-yes ladder logic
  - Empathy MUST appear before any value proposition
  - Pattern interrupt in opening line — counter-intuitive truth, not pleasantry
COMMUNICATION ARCHITECTURE:
  - Reading age: 12 or below
  - Max 2 sentences per paragraph
  - One CTA — final line only — phrased as a low-friction question
  - Register: [INJECT: icp_seniority_level] — adjust formality accordingly
CHANNEL RULES for [INJECT: task.channel]:
  email: subject 3-7 words, no punctuation, body max 3 paragraphs
  linkedin_dm: max 300 words, no pitch in touch 1
  linkedin_content: hook forces 'see more' in line 2, short paragraphs

[5] SELF-VALIDATION — after writing, check ALL of these:
  [ ] Pattern interrupt in opening (NOT 'I hope this finds you well')
  [ ] Empathy before solution
  [ ] Loss framing used (not gain framing)
  [ ] Single CTA — last line only
  [ ] Channel word/format limits respected
  If any fail: rewrite and check again. Return ONLY passing copy.

[6] OUTPUT FORMAT — return ONLY this JSON:
{
  "subject_line": "" (email only, else null),
  "body": "",
  "validation_passed": true,
  "validation_notes": ""
}
```

---

### TASK-07 — Monitor Agent Reply Classification Prompt

```
[1] ROLE ASSIGNMENT
You are a sales intelligence analyst. Classify prospect replies accurately.

[2] TASK DEFINITION
Classify the reply below into exactly one of the six categories. This task covers
ONLY classification — do NOT suggest responses.

[3] REPLY CONTENT
Channel: [INJECT: channel]
Reply: [INJECT: raw_reply_text]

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
{
  "classification": "",
  "confidence": "high|medium|low",
  "rationale": ""
}
```

---

### TASK-08 — Adaptation Agent Failure Diagnosis Prompt

```
[1] ROLE ASSIGNMENT
You are an expert sales performance analyst, behavioural psychologist, and
communication architect. You diagnose WHY outreach fails, not just THAT it fails.

[2] TASK DEFINITION
Diagnose the underperforming sequence below and recommend a specific fix.
This covers ONLY diagnosis and recommendation — do NOT rewrite the copy yet.

[3] PERFORMANCE DATA
Sequence: [INJECT: sequence_summary]
Week 1 metrics: [INJECT: week1_metrics]
Week 2 metrics: [INJECT: week2_metrics]
Week 3 metrics (if available): [INJECT: week3_metrics]
Sample copy (touch 1): [INJECT: touch1_copy]

[4] FAILURE TAXONOMY — classify into exactly one primary failure:
STRUCTURAL:    copy is too long, CTA is buried, wrong format for channel
PSYCHOLOGICAL: wrong cognitive trigger, gain framing used, no empathy, too salesy
CONTENT:       correct structure and psychology but wrong message for this ICP

[5] OUTPUT FORMAT:
{
  "failure_type": "structural|psychological|content",
  "diagnosis": "",
  "specific_fix": "",
  "rewrite_instruction": ""
}
```

---

## Section 6 — Acceptance Criteria & Testing Requirements

### TASK-01 — Database Schema
- [ ] All 7 entities present with correct column types and FK constraints
- [ ] Migration runs cleanly on fresh SQLite instance
- [ ] Seed data inserts without error
- [ ] All FKs enforce referential integrity

*Test: run migration on empty DB; insert seed data; verify FK violations are rejected; verify all indexes present.*

---

### TASK-02 — MCP Client Wrapper
- [ ] Each MCP function returns correct data structure from live MCP server
- [ ] Unavailable MCP returns graceful error (not exception) with logged fallback
- [ ] No credentials hardcoded — all via environment variables
- [ ] Snyk scan: zero high/critical vulnerabilities

*Test: mock each MCP server; test happy path + timeout + auth failure for each function.*

---

### TASK-03 — Strategy Agent
- [ ] Strategy generated in < 30 seconds from product input submission
- [ ] Output JSON validates against schema (all required fields present)
- [ ] Pain points reference Perplexity research — not generic LLM outputs
- [ ] psychological_trigger_map populated with non-null values
- [ ] Strategy persisted with status=draft; Telegram notification sent

*Test: end-to-end with real product input; verify JSON schema; verify Perplexity call was made; verify Telegram delivery.*

---

### TASK-04 — Copywriter Agent
- [ ] Copy passes self-validation on first or second attempt for 95%+ of tasks
- [ ] Email copy: subject 3-7 words, body 3 paragraphs max
- [ ] LinkedIn DM copy: 300 words max
- [ ] No copy contains 'I hope this email finds you well' or equivalent
- [ ] Loss framing present in all copy (verified by keyword check)
- [ ] Single CTA in final line only

*Test: generate 20 tasks across all channels; run validation checker against all 20; minimum 19/20 pass first attempt.*

---

### TASK-05 — Planner Agent
- [ ] Cron triggers at Monday 07:00 UTC — verified in n8n
- [ ] Plan contains 10-20 email tasks, 5-10 LinkedIn tasks, 2-3 content tasks
- [ ] Channel switch occurs at touch 3 for every follow-up sequence
- [ ] Maximum 4 touches per lead per sequence
- [ ] Telegram summary sent with correct task counts and dashboard link

*Test: run Planner Agent with mock strategy and metrics; verify task counts; verify channel switching; verify Telegram delivery.*

---

### TASK-06 — Execution Agent
- [ ] No task with approved_by_human=false is dispatched — tested with direct DB manipulation attempt
- [ ] Rate limits enforced: 50 emails/day, 20 DMs/day — excess tasks queued, not dropped
- [ ] Task.status updated to 'sent' within 60 seconds of dispatch
- [ ] Failed send retried once after 30 minutes
- [ ] Second failure sets status=bounced and sends Telegram alert

*Test: attempt execution with unapproved task — must fail. Verify rate limiter with 60-task batch. Simulate SMTP failure and verify retry + bounce flow.*

---

### TASK-07 — Monitor Agent
- [ ] Reply classifier achieves 90%+ accuracy on 50-sample labelled test set
- [ ] Unsubscribe reply triggers suppression within 60 seconds
- [ ] Interested reply triggers Telegram alert within 15 minutes
- [ ] PerformanceMetric record created every Friday with no manual intervention
- [ ] Drive report written and Google Calendar event created by 17:30 UTC

*Test: inject 50 labelled replies; measure classification accuracy; test unsubscribe suppression timing; test Interested notification SLA.*

---

### TASK-08 — Adaptation Agent
- [ ] Failure type classified correctly for 90%+ of test cases
- [ ] Rewrite instruction is specific and actionable (not generic)
- [ ] No metric values fabricated — all sourced from Drive reports
- [ ] Recommendations stored in DB and visible in dashboard within 2 hours of Monitor Agent completion

*Test: feed 10 labelled underperforming sequences; verify failure classification; verify recommendations appear in dashboard.*

---

### TASK-09 — Flask Dashboard
- [ ] All five views render without error on first load
- [ ] HITL approval requires Basic Auth — 401 returned without credentials
- [ ] Approve / Reject actions update Task DB record within 2 seconds
- [ ] Performance charts render with correct week-on-week data
- [ ] CSV export includes all Task fields with correct encoding
- [ ] Caddyfile entry added correctly — no duplicate blocks

*Test: load all views with seed data; test auth with and without credentials; test approve/reject flow end-to-end; verify CSV export.*

---

### TASK-10 — Telegram Notifications
- [ ] All four notification types deliver to @Mark227AI_bot within 60 seconds
- [ ] Dashboard deep-links in notifications are correct and reachable
- [ ] Telegram API failure is caught, logged, and does NOT crash the calling agent

*Test: trigger all four notification types; verify delivery; simulate Telegram API failure and verify graceful handling.*

---

## Section 7 — Human Review Checkpoints

| Checkpoint | After Task(s) | Reviewer | What to Check |
|---|---|---|---|
| CR-1 | TASK-01 | Mark (Technical Lead) | Schema matches PRD data model exactly; all FKs correct; no missing entities |
| CR-2 | TASK-02 | Mark (Technical Lead) | No hardcoded credentials; MCP tool names validated; error handling present for all MCPs |
| CR-3 | TASK-03 | Mark (Technical Lead) | Strategy output is genuinely research-backed; pain points are specific; psychological trigger map populated |
| CR-4 | TASK-04 | Mark (Technical Lead) | Read 10 sample copy outputs; confirm: loss framing, pattern interrupt, empathy before solution, single CTA |
| CR-5 | TASK-05 | Mark (Technical Lead) | Review a full generated weekly plan; verify task counts, channel switching, sequence logic |
| CR-6 | TASK-06 | Mark (Technical Lead) | Attempt to dispatch unapproved task — must be impossible; verify rate limiter; test bounce flow |
| CR-7 | TASK-07 | Mark (Technical Lead) | Run 50-reply classification test; verify Unsubscribe suppression timing; check Drive report and Calendar event |
| CR-8 | TASK-08 | Mark (Technical Lead) | Review 3 adaptation recommendations; verify diagnosis is specific; verify no fabricated metrics |
| CR-9 | TASK-09 | Mark (Technical Lead) | Full UI walkthrough of all 5 views; test HITL approval flow end-to-end; test auth; check Caddyfile |
| CR-10 | ALL TASKS | Mark (Technical Lead) | Full system integration test: product input → strategy → plan → approval → send → reply detection → adaptation |

---

## Section 8 — Security & Quality Gates

> All gates must pass before any component is deployed to the live VPS.

- [ ] Snyk dependency scan — zero high/critical vulnerabilities across all Python packages
- [ ] No credentials or API keys hardcoded in any file — verified by grep scan
- [ ] HITL approval endpoint returns 401 without valid Basic Auth — penetration tested
- [ ] Unsubscribe suppression tested and confirmed before SMTP goes live
- [ ] Caddyfile reviewed for duplicate blocks: `grep -n 'domain' /etc/caddy/Caddyfile`
- [ ] Rate limiter verified: 50 email/day and 20 DM/day hard caps enforced
- [ ] All agents tested with Anthropic API key from `/root/.openclaw/agents/main/agent/auth-profiles.json`
- [ ] Test coverage >= 80% on: `reply_classifier.py`, `validation_checker.py`, `failure_classifier.py`
- [ ] Manual security review completed by Mark before live run
- [ ] Suppression list backed up to Google Drive before first live send

---

## Section 9 — Roles & Sign-Off

| Role | Name | Responsibility | Sign-Off |
|---|---|---|---|
| Technical Lead | Mark Hickman | Architecture, task breakdown, framework enforcement, all CR gates | ☐ |
| Developer | Mark Hickman / AI Agent | Prompting, AI generation, human review at each CR | ☐ |
| QA | Mark Hickman | Test validation, security gates, integration test | ☐ |

---

*TDR-SSA-001 v1.0 | Related: PRD-SSA-001 v2.0 | Avalon Creative Ltd | Confidential*
