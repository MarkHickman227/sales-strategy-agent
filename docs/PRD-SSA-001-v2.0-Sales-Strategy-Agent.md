# AVALON CREATIVE LTD
## Product Requirements Document — Version 2.0
### Sales Strategy & Execution Agent
**PRD-SSA-001 | v2.0 | May 2026**

| Field | Detail |
|---|---|
| Document ID | PRD-SSA-001 |
| Version | 2.0 — Updated: Behavioural Psychology + Communication + Channel Experts + MCP Integration |
| Status | Draft — Awaiting Review |
| Author | Avalon Creative Ltd |
| Date | May 2026 |
| Supersedes | PRD-SSA-001 v1.0 |

---

## 1. Executive Summary & The Core Loop

### 1.1 Problem & Goal

Sales strategy formation and tactical execution are time-intensive, human-dependent processes. Most solo consultants and small commercial teams can define a good strategy but lack the bandwidth to maintain, adapt, and execute it consistently across channels and over time.

The Sales Strategy & Execution Agent (SSEA) v2.0 automates this entire lifecycle. It adds three new intelligence layers to v1.0 — Behavioural Psychology, Communication Architecture, and Channel Expertise — plus MCP integrations that connect the agent directly to Gmail, Google Calendar, Google Drive, n8n, LinkedIn, and Perplexity. The result is an agent that doesn't just execute a plan; it understands why people respond, how to structure messages for maximum impact, and which channel mechanics drive results.

### 1.2 The Core Loop

```
PRODUCT INPUT (name, description, ICP, pricing, positioning)
→ STRATEGY FORMATION AGENT — market research (Perplexity MCP) + pain point mapping
  + channel selection + psychological trigger framework + messaging architecture
→ TACTICAL PLAN AGENT — weekly action queue with channel-specific sequencing
→ COPYWRITER AGENT — copy using behavioural psychology + communication architecture
  + channel grammar
→ EXECUTION AGENT — dispatches via Gmail MCP (email) + LinkedIn MCP (DMs + content)
→ MONITOR AGENT — reads reply signals from Gmail MCP + LinkedIn MCP;
  classifies responses; writes PerformanceMetric
→ ADAPTATION AGENT — diagnoses underperformance (psychological / structural / content);
  rewrites; rebalances
→ REPORTING — weekly summary to Google Drive MCP; Mark notified via Google Calendar MCP
→ LOOP repeats weekly
```

---

## 2. Nine Intelligence Layers

Every agent draws on nine competency layers expressed as structured system prompt sections injected at runtime into each LLM call.

| # | Layer | Role in Agent | Primary Agent(s) |
|---|---|---|---|
| 1 | Sales & Consultative Selling | Strategy formation, pain-point mapping, tier selection, value framing, objection logic | Strategy Agent |
| 2 | Prospecting & Lead Generation | Target identification, ICP scoring, segment prioritisation, lead list management | Planner Agent |
| 3 | Qualification & Discovery | BANT filtering, lead quality scoring, disqualification logic, segment routing | Strategy Agent, Planner Agent |
| 4 | Copywriting & Content | Raw message generation — structure, flow, hook, body, CTA | Copywriter Agent |
| 5 | Data Analysis & Analytics | Performance metric evaluation, threshold logic, trend detection, adaptation triggers | Monitor Agent, Adaptation Agent |
| 6 | AI Prompting & Prompt Engineering | Agent prompt architecture, JSON output enforcement, context injection, fault prevention | All agents |
| 7 | Behavioural Psychology | Emotional framing, cognitive trigger selection, loss aversion, micro-yes laddering, empathy mapping, commitment & consistency sequencing | Copywriter Agent, Adaptation Agent |
| 8 | Communication Architecture | Register calibration, tone per channel, sentence rhythm, reading age, structural diagnosis, clarity vs brevity | Copywriter Agent, Adaptation Agent |
| 9 | Channel Expertise | Cold email mechanics, LinkedIn DM grammar, LinkedIn content algorithm, follow-up sequencing, channel-switching tactics, spam avoidance | Planner Agent, Copywriter Agent, Execution Agent |

### 2.1 Behavioural Psychology Layer — Detail

| Mechanism | Application in Agent |
|---|---|
| Loss Aversion Framing | Pain points expressed as ongoing losses. "You are losing £X per month" outperforms "You could save £X per month." |
| Micro-Yes Laddering | Follow-up sequences extract progressively larger commitments: Reply → Clarification → Call → Proposal. |
| Pattern Interrupt | Opening lines disrupt autopilot scanning. Counter-intuitive truth + pivot question. Never a pleasantry. |
| Empathy Mapping | Before any value proposition, the agent reflects the prospect's pain back in their own language. |
| Commitment & Consistency | Once a prospect has replied, follow-up invokes prior engagement as a soft anchor. |
| Social Proof Sequencing | Proof introduced at stage 3, not stage 1. Early proof triggers scepticism; late proof triggers validation. |

### 2.2 Communication Architecture Layer — Detail

| Rule | Detail |
|---|---|
| Register calibration | ICP seniority detected; register adjusted accordingly. Law firm MD ≠ startup founder. |
| Reading age | All copy written at Reading Age 12 or below. Simplicity signals confidence. |
| Sentence rhythm | Maximum 2 sentences per paragraph in cold outreach. Short sentences after long ones create pace. |
| Structural diagnosis | Underperformance classified as Structural / Content / Psychological. Each has a different fix. |
| CTA clarity | One CTA per message. Last line only. Never buried. Phrased as a low-friction question. |

### 2.3 Channel Expertise Layer — Detail

| Channel | Governing Rules |
|---|---|
| Cold Email | Subject: 3-7 words, no punctuation, curiosity or specificity trigger. Body: 3 paragraphs max. Send time: Tue-Thu 07:00-09:00 or 16:00-17:00. Sequence: Day 1, 4, 8, 14. Avoid: 'free', 'guaranteed', excessive punctuation, ALL CAPS. |
| LinkedIn DM | 300 words max. No pitch in message 1. Message 2: one question only. Message 3: value offer with social proof. Never InMail for first touch on warm prospects. |
| LinkedIn Content | Hook: first 2 lines must force 'see more'. Short paragraphs, line breaks. Reply to every comment within 2 hours. Post time: Tue-Thu 08:00-09:00. |
| Follow-up Sequencing | Maximum 4 touches per sequence. Channel switch required at touch 3. Touch 4 is the breakup message. Never chase more than 4 times. |

---

## 3. MCP Integration Architecture

The SSEA connects to six MCP servers. Four are already connected to the Avalon Claude instance. Two require addition. All MCP calls are orchestrated via n8n nodes.

### 3.1 MCP Server Registry

| MCP Server | Status | URL / Endpoint | Agent Role | Priority |
|---|---|---|---|---|
| n8n | Connected | markhickman227.app.n8n.cloud | Orchestration, workflow triggers, HITL approval gates | P0 — Critical |
| Gmail | Connected | gmailmcp.googleapis.com/mcp/v1 | Reply detection, prospect classification, outbound email, feedback loop | P0 — Critical |
| Google Calendar | Connected | calendarmcp.googleapis.com/mcp/v1 | Meeting scheduling, weekly cycle visibility, cron event creation | P0 — Critical |
| Google Drive | Connected | drivemcp.googleapis.com/mcp/v1 | Strategy doc storage, weekly plan output, performance report archival | P1 — High |
| LinkedIn MCP | ADD — Priority | pulsemcp.com hosted LinkedIn MCP | DM send/receive, content posting, inbox monitoring, reply classification | P0 — Critical |
| Perplexity / Web Search | ADD — Priority | Perplexity MCP | Live market research for Strategy Agent | P1 — High |
| Apollo.io / Hunter.io | v2 | TBC | Prospect enrichment, email verification, firmographic data | P2 — v2 |
| Calendly | v2 | TBC | Automated meeting booking on positive reply | P2 — v2 |

### 3.2 MCP Integration by Agent

| Agent | MCP Calls | Purpose |
|---|---|---|
| Strategy Agent | Perplexity MCP — research | Competitor pricing, sector news, prospect signals before forming strategy |
| Strategy Agent | Google Drive MCP — write | Save strategy document to Drive on approval |
| Planner Agent | Google Drive MCP — read | Read approved strategy doc to inform weekly plan |
| Copywriter Agent | None (LLM only) | Copy generation is LLM-internal |
| Execution Agent | Gmail MCP — send | Dispatch approved email tasks |
| Execution Agent | LinkedIn MCP — send | Dispatch approved DM tasks and content posts |
| Monitor Agent | Gmail MCP — read | Scan inbox for replies; classify response type |
| Monitor Agent | LinkedIn MCP — read | Scan DM inbox for replies; classify response type |
| Monitor Agent | Google Drive MCP — write | Write weekly performance report |
| Monitor Agent | Google Calendar MCP — write | Create calendar event for weekly review |
| Adaptation Agent | Google Drive MCP — read | Read last 4 weeks of performance reports |
| Adaptation Agent | n8n MCP — trigger | Trigger next week's plan generation after adaptation confirmed |

### 3.3 Gmail MCP — Reply Classification Logic

| Classification | Signal Words / Patterns | Agent Action |
|---|---|---|
| Interested | 'yes', 'tell me more', 'sounds interesting', 'let's talk', '?' | Flag warm; schedule follow-up call; Calendar MCP proposes meeting slot |
| Not Interested | 'no thanks', 'not for us', 'remove me', 'not right now' | Mark cold; remove from active sequence; log reason |
| Unsubscribe | 'unsubscribe', 'stop', 'remove me from your list' | Immediate suppression across all channels |
| Out of Office | OOO auto-reply detected | Pause sequence; resume after OOO end date |
| Bounce | Delivery failure notice | Mark invalid; flag for enrichment; remove from sequence |
| Neutral / Unclear | No clear signal | Flag for Mark's manual review via dashboard |

---

## 4. Data Model — Updated

### 4.1 Product

| Property | Type | Notes |
|---|---|---|
| id | uuid | Auto-generated |
| name | string | Required |
| description | text | Long-form LLM context |
| icp | text | Ideal Customer Profile definition |
| pricing_tier | string | entry / core / premium |
| pricing_value | string | Human-readable price or range |
| positioning | text | Headline + subhead + differentiator |
| created_at | timestamp | Set on insert |

### 4.2 Strategy

| Property | Type | Notes |
|---|---|---|
| id | uuid | Auto-generated |
| product_id | uuid | FK → Product |
| status | string | draft / active / archived |
| pain_points | json | Array of { pain, impact, cognitive_trigger, loss_frame } |
| channels | json | Array of { channel, priority, rationale } |
| messaging_framework | json | { hook, value_props[], objections[], cta } |
| psychological_trigger_map | json | { primary, secondary, sequence_logic } |
| created_at | timestamp | Set on insert |
| last_reviewed_at | timestamp | Updated by Adaptation Agent weekly |

### 4.3 TacticalPlan

| Property | Type | Notes |
|---|---|---|
| id | uuid | Auto-generated |
| strategy_id | uuid | FK → Strategy |
| week_commencing | date | ISO date of Monday |
| tasks | json | Array of Task objects |
| status | string | planned / in_progress / complete |
| created_at | timestamp | Set on insert |

### 4.4 Task

| Property | Type | Notes |
|---|---|---|
| id | uuid | Auto-generated |
| plan_id | uuid | FK → TacticalPlan |
| type | string | cold_email / linkedin_dm / follow_up / content / qualification |
| channel | string | email / linkedin / content |
| target_segment | string | ICP segment label |
| copy | text | LLM-generated message body |
| status | string | pending / approved / sent / replied / bounced |
| approved_by_human | boolean | Default: false — HITL gate |
| scheduled_at | timestamp | Nullable — set when approved |
| sent_at | timestamp | Nullable — set on dispatch |
| created_at | timestamp | Set on insert |

### 4.5 PerformanceMetric

| Property | Type | Notes |
|---|---|---|
| id | uuid | Auto-generated |
| plan_id | uuid | FK → TacticalPlan |
| week_commencing | date | Matches TacticalPlan.week_commencing |
| emails_sent | integer | Count |
| open_rate | float | 0.0–1.0 |
| reply_rate | float | 0.0–1.0 |
| meetings_booked | integer | Count |
| close_rate | float | 0.0–1.0 |
| revenue_pipeline | float | GBP value of active opportunities |
| created_at | timestamp | Set on insert |

### 4.6 ReplyEvent (new in v2.0)

| Property | Type | Notes |
|---|---|---|
| id | uuid | Auto-generated |
| task_id | uuid | FK → Task |
| channel | string | email / linkedin |
| raw_reply | text | Full reply content for audit trail |
| classification | string | interested / not_interested / unsubscribe / ooo / bounce / unclear |
| classified_by | string | monitor_agent / human |
| classified_at | timestamp | Set on classification |
| actioned | boolean | Default: false |
| created_at | timestamp | Set on insert |

### 4.7 LeadEnrichment (new in v2.0 — v2 build ready)

| Property | Type | Notes |
|---|---|---|
| id | uuid | Auto-generated |
| lead_email | string | Reference to lead in DM Campaign Engine |
| company_name | string | From Apollo/Hunter MCP in v2 |
| company_size | string | Headcount band e.g. '10-50' |
| sector | string | e.g. 'Law Firm', 'Accountancy' |
| linkedin_url | string | Nullable — populated by LinkedIn MCP |
| recent_news | text | Nullable — Perplexity MCP research |
| enriched_at | timestamp | Set on enrichment |
| source | string | perplexity / apollo / hunter / manual |

---

## 5. User Stories & Acceptance Criteria

### US-001 — Strategy Formation [P0]
As Mark, I want to input a product description and have the agent produce a complete sales strategy so that I don't have to manually research and build one.

| # | Acceptance Criterion |
|---|---|
| AC1 | Agent accepts product name, description, ICP, and pricing via structured input or JSON payload |
| AC2 | Agent calls Perplexity MCP for market research before generating pain points |
| AC3 | Agent produces: pain points (3 min), channel priorities, messaging framework, psychological trigger map |
| AC4 | Strategy persisted with status=draft; Mark reviews before activation |
| AC5 | Only one strategy per product may have status=active |

### US-002 — Weekly Tactical Plan Generation [P0]
As Mark, I want the agent to automatically generate a week's outreach and content tasks every Monday so that the pipeline never stalls.

| # | Acceptance Criterion |
|---|---|
| AC1 | Cron triggers every Monday at 07:00 UTC |
| AC2 | Agent reads active Strategy and last week's PerformanceMetrics before generating |
| AC3 | Plan contains: 10-20 email tasks, 5-10 LinkedIn DM tasks, 2-3 content tasks |
| AC4 | Each task includes: type, channel, target segment, and validated copy |
| AC5 | Mark notified via Telegram with summary and dashboard link |

### US-003 — Human-in-the-Loop Approval [P0]
As Mark, I want to review and approve tasks before they are sent so that no outreach goes out without my sign-off.

| # | Acceptance Criterion |
|---|---|
| AC1 | Dashboard shows all pending tasks grouped by type with copy visible inline |
| AC2 | Mark can approve individual tasks, approve all, or reject with a note |
| AC3 | Rejected tasks are regenerated and resubmitted for approval |
| AC4 | No task with approved_by_human=false is dispatched under any circumstances |
| AC5 | Approval state logged with timestamp for audit trail |

### US-004 — Outreach Execution [P0]
As Mark, I want approved tasks to be sent automatically via the correct channel so that execution requires zero manual effort.

| # | Acceptance Criterion |
|---|---|
| AC1 | Email tasks route via Gmail MCP from markhickman@avaloncreativeltd.com |
| AC2 | LinkedIn DM tasks dispatched via LinkedIn MCP |
| AC3 | Rate limits enforced: 50 emails/day, 20 LinkedIn DMs/day |
| AC4 | Task.status updated to 'sent' within 60 seconds of dispatch |
| AC5 | Failed sends retried once after 30 minutes; second failure = bounced + Telegram alert |

### US-005 — Performance Monitoring [P1]
As Mark, I want the agent to read weekly performance data and surface what's working so that I can make informed decisions without manual reporting.

| # | Acceptance Criterion |
|---|---|
| AC1 | Monitor Agent reads Gmail MCP + LinkedIn MCP inboxes every Friday at 17:00 UTC |
| AC2 | PerformanceMetric record created per week |
| AC3 | Dashboard shows week-on-week: open rate, reply rate, meetings booked, close rate |
| AC4 | If open rate < 20% or reply rate < 3%, Mark notified via Telegram |
| AC5 | Raw data exportable as CSV |

### US-006 — Strategy Adaptation [P1]
As Mark, I want the agent to rewrite underperforming copy and adjust channel mix automatically.

| # | Acceptance Criterion |
|---|---|
| AC1 | Adaptation runs every Friday after performance read |
| AC2 | open rate < 20% for 2 consecutive weeks → 3 alternative subject lines generated |
| AC3 | reply rate < 3% for 2 consecutive weeks → email body rewritten with different hook |
| AC4 | LinkedIn reply rate > 2x email → following week shifts to 60/40 LinkedIn/email |
| AC5 | All adaptations logged with rationale; Mark confirms before next plan generates |

### US-007 — Live Market Research [P1]
As Mark, I want the Strategy Agent to research the market before forming a strategy so that pain points reflect current reality.

| # | Acceptance Criterion |
|---|---|
| AC1 | Strategy Agent calls Perplexity MCP with product category + target sector + competitor names |
| AC2 | Research output injected into strategy formation prompt as context |
| AC3 | Strategy document in Drive includes 'Research Sources' section |
| AC4 | If Perplexity MCP unavailable, falls back to web_search tool and logs the fallback |
| AC5 | Research refreshed every 4 weeks for active strategies |

### US-008 — Reply Detection & Classification [P0]
As Mark, I want the agent to automatically read and classify all prospect replies so that no interested lead goes unactioned.

| # | Acceptance Criterion |
|---|---|
| AC1 | Monitor Agent reads Gmail inbox every Friday via Gmail MCP |
| AC2 | Monitor Agent reads LinkedIn DM inbox every Friday via LinkedIn MCP |
| AC3 | Every reply classified into one of six categories; ReplyEvent record created |
| AC4 | 'Interested' replies trigger Telegram notification within 15 minutes |
| AC5 | 'Unsubscribe' triggers immediate suppression across all channels |
| AC6 | 'Unclear' replies surfaced in dashboard for Mark's manual classification |

### US-009 — Behavioural Psychology Copy Validation [P1]
As Mark, I want all copy validated against the behavioural psychology framework before it reaches my approval queue.

| # | Acceptance Criterion |
|---|---|
| AC1 | Copywriter Agent runs self-validation: pattern interrupt, empathy before solution, single CTA, loss framing |
| AC2 | Copy that fails validation is rewritten automatically — Mark never sees a failed draft |
| AC3 | Validation pass/fail log stored per task |
| AC4 | Adaptation Agent uses validation logs to identify underperforming psychological mechanisms |

### US-010 — Calendar Integration [P1]
As Mark, I want the agent to propose meeting slots automatically when a prospect replies with interest.

| # | Acceptance Criterion |
|---|---|
| AC1 | 'Interested' reply → Google Calendar MCP checks Mark's availability for next 5 business days |
| AC2 | Agent generates reply email proposing 2-3 specific slots (not a Calendly link) |
| AC3 | Reply queued for Mark's HITL approval before sending |
| AC4 | Confirmed meeting created in Google Calendar with prospect name, company, context notes |
| AC5 | Meeting details logged against the lead in task DB |

---

## 6. Agent Architecture

### 6.1 System Prompt Structure — All Agents

| Section | Content | v2 Change |
|---|---|---|
| 1 — Role | What the agent is and what it must produce | Unchanged |
| 2 — Context | Product, strategy, performance data (injected at runtime) | + MCP research output injected |
| 3 — Sales Framework | Consultative selling logic, ICP, pain points, tier selection | Unchanged |
| 4 — Constraints | Output format, length limits, never-do items | Unchanged |
| 5 — Output Format | Explicit JSON schema | Unchanged |
| 6 — Channel Rules | Channel-specific grammar, mechanics, and limits | NEW in v2 |
| 7 — Behavioural Psychology | Loss framing, pattern interrupt, micro-yes ladder, empathy map | NEW in v2 |
| 8 — Communication Architecture | Register, reading age, rhythm, CTA rules, structural validation | NEW in v2 |

### 6.2 Agent Roster

| Agent | Framework | v2 Changes |
|---|---|---|
| Strategy Agent | LangGraph | + Perplexity MCP research; + psychological trigger map generation |
| Planner Agent | LangGraph | + Reply classification input; + channel-switching logic |
| Copywriter Agent | LangGraph | + Behavioural Psychology + Communication Architecture layers; + self-validation pass |
| Execution Agent | n8n | + Gmail MCP replaces direct SMTP; + LinkedIn MCP for DM and content |
| Monitor Agent | LangGraph | + Gmail/LinkedIn MCP reply ingestion; + ReplyEvent creation; + Calendar MCP logging |
| Adaptation Agent | LangGraph | + Structural/psychological/content failure diagnosis; + Drive MCP 4-week trend reading |

---

## 7. Key Workflows

### 7.1 Strategy Formation

```
TRIGGER: Mark submits product input via dashboard

→ CALL Perplexity MCP: market research query
→ CALL Claude: generate pain_points[], channel_priorities[], messaging_framework{},
  psychological_trigger_map{}
→ PERSIST Strategy { status: 'draft' }
→ WRITE strategy doc to Google Drive MCP
→ NOTIFY Mark via Telegram: 'Strategy draft ready for review'
→ WAIT for Mark approval
   IF approved  → SET status = 'active'
   IF rejected  → DELETE draft, prompt re-input
   IF edited    → SAVE edits, SET status = 'active'
```

### 7.2 Weekly Tactical Plan

```
TRIGGER: Cron — Monday 07:00 UTC

→ FETCH active Strategy
→ READ last week's PerformanceMetric + ReplyEvent classifications
→ CALL Claude (Planner Agent): generate Task[] for the week
   - 10-20 email tasks, 5-10 LinkedIn tasks, 2-3 content tasks
   - Apply channel-switching logic at touch 3
→ FOR EACH Task: CALL Copywriter Agent → generate + validate copy
→ PERSIST TacticalPlan { status: 'planned' }
→ PERSIST Task[] { status: 'pending', approved_by_human: false }
→ NOTIFY Mark: 'Weekly plan ready — [N] tasks awaiting approval'
```

### 7.3 Execution

```
TRIGGER: Mark approves task(s) in dashboard

→ SET Task.approved_by_human = true
→ ROUTE by Task.channel:
   IF 'email'    → Gmail MCP send → SET status = 'sent', sent_at = NOW()
   IF 'linkedin' → LinkedIn MCP DM send → SET status = 'sent', sent_at = NOW()
   IF 'content'  → LinkedIn MCP post → SET status = 'sent', sent_at = NOW()

→ ON failure → retry after 30 min
   IF retry fails → SET status = 'bounced'
                    NOTIFY Mark via Telegram
```

### 7.4 Monitor & Adapt

```
TRIGGER: Cron — Friday 17:00 UTC

→ READ Gmail MCP inbox → classify replies → CREATE ReplyEvent records
→ READ LinkedIn MCP inbox → classify replies → CREATE ReplyEvent records
→ IF classification = 'unsubscribe' → suppress lead immediately (all channels)
→ IF classification = 'interested'  → NOTIFY Mark via Telegram (< 15 min SLA)
                                       CHECK Google Calendar MCP availability
→ CALCULATE PerformanceMetric for the week
→ WRITE weekly report to Google Drive MCP
→ CREATE Google Calendar event: 'Week [N] reviewed'

→ EVALUATE thresholds:
   IF open_rate < 0.20 for 2 weeks  → diagnose failure type → generate 3 subject alternatives
   IF reply_rate < 0.03 for 2 weeks → diagnose failure type → rewrite body with new hook
   IF linkedin > 2x email reply rate → shift next plan to 60/40 LinkedIn/email

→ PRESENT recommendations to Mark for confirmation
→ ON confirmation → feed into next Monday's Planner Agent run
```

---

## 8. Error Handling

| Scenario | Handling |
|---|---|
| No active strategy | Planner skips; Telegram alert: 'No active strategy — please create one.' |
| LLM API timeout | Retry once after 60 seconds. On second failure, log and notify Mark. No partial plans. |
| SMTP / Gmail MCP failure | Retry after 30 minutes. On second failure: status=bounced, Telegram alert. |
| No performance data (first week) | Monitor Agent skips threshold evaluation. Logs: 'Insufficient data.' |
| Mark does not approve by Wednesday | Reminder at Wednesday 09:00 UTC. Plan expires Friday if unapproved. |
| LLM returns malformed JSON | Retry with explicit correction instruction. On second failure, flag to Mark. |
| Duplicate lead outreach | Cross-reference sent_at log before dispatching. Skip if contacted in last 14 days. |
| Perplexity MCP unavailable | Fall back to web_search tool; log fallback; continue strategy generation. |
| LinkedIn MCP unavailable | Queue LinkedIn tasks; notify Mark; retry next hour. |

---

## 9. Dashboard Specification

Flask dashboard on port 5063. HTTP Basic Auth. Consistent with existing Avalon dashboard patterns.

| View | Content |
|---|---|
| Strategy Overview | Active strategy — pain points, channels, messaging framework, psychological trigger map. Edit controls. |
| Weekly Plan | Task queue grouped by type. Copy visible inline. Approve All / Individual / Reject controls. |
| Performance | Week-on-week charts: open rate, reply rate, meetings booked. Traffic-light threshold indicators. |
| Adaptation Recommendations | Current Adaptation Agent proposals. Accept / Modify / Reject per recommendation. |
| Task Log | Full audit trail — all tasks with status, sent_at, approved_by, channel, classification. CSV export. |

---

## 10. Out of Scope — v2.0

| Item | Rationale |
|---|---|
| Multi-user authentication | Single operator. v3 consideration. |
| Apollo / Hunter MCP enrichment | Schema ready (LeadEnrichment entity); implementation deferred to v2. |
| Calendly MCP | Google Calendar MCP covers meeting scheduling for MVP. |
| CRM integration | SQLite + Drive covers MVP. |
| Parallel A/B testing | Sequential adaptation only in MVP. |
| Revenue attribution / closed-won | Pipeline tracked; actual close data is manual input. |
| Multi-product concurrent strategies | One active strategy per product. Multi-product is v3. |

---

## 11. Delivery Plan

| Phase | Scope | Target |
|---|---|---|
| Phase 1 | Data model v2 (+ ReplyEvent, LeadEnrichment), SQLite setup, Flask dashboard shell, Strategy Agent with Perplexity MCP | Week 1-2 |
| Phase 2 | Copywriter Agent with all 9 intelligence layers + self-validation pass | Week 3 |
| Phase 3 | Planner Agent, Execution Agent with Gmail MCP + LinkedIn MCP, HITL approval flow | Week 4-5 |
| Phase 4 | Monitor Agent with Gmail/LinkedIn reply ingestion + ReplyEvent classification; Calendar MCP; Adaptation Agent | Week 6-7 |
| Phase 5 | Google Drive MCP weekly reporting; performance dashboard; Telegram notifications; CSV export | Week 8 |
| Phase 6 | Error handling, retry logic, duplicate suppression, audit trail, spam compliance review | Week 9 |
| Phase 7 | First live weekly cycle; Mark reviews all outputs; prompt iteration | Week 10 |

### MVP Success Criteria

- Strategy Agent produces a research-backed strategy in < 10 minutes
- All copy passes behavioural psychology self-validation before reaching Mark's queue
- Zero outreach sent without Mark's explicit HITL approval
- Interested reply detected and Mark notified within 15 minutes
- Meeting slot proposed automatically on positive reply classification
- Weekly performance report written to Drive every Friday without manual intervention
- Adaptation recommendations produced for any underperforming sequence after 2 weeks

---

## Document Sign-Off

| Role | Name | Date | Signature |
|---|---|---|---|
| Author / Product Owner | Mark Hickman | May 2026 | |
| Technical Lead | Mark Hickman | May 2026 | |
| Reviewer | | | |

*PRD-SSA-001 v2.0 | Avalon Creative Ltd | Confidential*
