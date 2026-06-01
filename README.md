# Sales Strategy & Execution Agent (SSEA)

Implementation of **PRD-SSA-001 v2.0** and **TDR-SSA-001** for Avalon Creative Ltd.

## What's included

| TDR Task | Component |
|----------|-----------|
| TASK-01 | SQLite schema, migrations, seed data |
| TASK-02 | MCP client wrapper (`mock` and `live` modes) |
| TASK-03 | Strategy Agent |
| TASK-04 | Copywriter Agent + validation |
| TASK-05 | Planner Agent |
| TASK-06 | Execution service + n8n workflow export |
| TASK-07 | Monitor Agent |
| TASK-08 | Adaptation Agent |
| TASK-09 | Flask dashboard (port 5063, Basic Auth, HITL) |
| TASK-10 | Telegram notifier |

## Quick start

```powershell
cd C:\Users\User\Projects\sales-strategy-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python scripts\init_db.py
python run_dashboard.py
```

Open `http://localhost:5063` and sign in with the credentials from `.env`.

Default credentials if unchanged:
- User: `mark`
- Password: `changeme`

## Environment

Copy `.env.example` to `.env` and set:

- `ANTHROPIC_API_KEY` — for live LLM strategy/copy generation
- `TELEGRAM_BOT_TOKEN` — for Ava bot notifications
- `SSEA_DASHBOARD_PASSWORD` — change from default before deployment
- `SSEA_MCP_MODE=mock` — local dev without live MCP servers
- `SSEA_MCP_MODE=live` — production with MCP URLs configured

## Dashboard workflow

1. **Strategy** → Add Product → Generate Strategy → Activate
2. **Weekly Plan** → Generate Plan → Approve tasks → Dispatch Approved
3. **Performance** → Run Monitor Agent
4. **Adaptation** → Review recommendations → Accept/Reject
5. **Task Log** — audit trail + CSV export

## Agent CLI (cron / n8n)

```powershell
python scripts\run_agent.py planner
python scripts\run_agent.py monitor
python scripts\run_agent.py adaptation
python scripts\run_agent.py execution
python scripts\run_agent.py weekly-cycle
python scripts\run_agent.py strategy --product-id <uuid>
```

Suggested n8n schedule:
- Monday 07:00 UTC → `planner`
- Every 15 min → `execution`
- Friday 17:00 UTC → `weekly-cycle`

## VPS deployment

```bash
bash deploy/install_vps.sh
```

Then edit `/root/ssea/.env`, merge `deploy/Caddyfile.snippet` into Caddy, and import `workflows/execution_workflow.json` into n8n.

Validate production env before go-live:

```powershell
python scripts\validate_env.py
```

## Security notes

- No task dispatches unless `approved_by_human=true`
- All secrets via environment variables only
- HTTP Basic Auth required on dashboard routes (except `/health`)
- Unsubscribe replies trigger immediate lead suppression

## Tests

```powershell
pytest
```

## Docs

- `docs/PRD-SSA-001-v2.0-Sales-Strategy-Agent.md`
- `docs/TDR-SSA-001-Sales-Strategy-Agent.md`

Copy your PRD/TDR markdown files into `docs/` if not already present.

## Deployment (VPS)

Target path on VPS per TDR: `/root/ssea/ssea.db`

1. Copy project to VPS
2. Set `.env` with live MCP credentials
3. Run `python scripts/init_db.py`
4. Run dashboard on port `5063`
5. Add Caddy block for `ssea.avaloncreativeltd.com`
6. Import `workflows/execution_workflow.json` into n8n

## Next steps

- Connect live MCP servers and validate tool names against real endpoints
- Run full integration test: product → strategy → plan → approval → send → monitor → adaptation
- Configure Telegram bot token for production notifications
