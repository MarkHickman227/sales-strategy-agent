import pytest

from ssea.database.db_init import init_db
from ssea.database.repository import Repository
from ssea.services.validation_checker import validate_copy
from ssea.services.reply_classifier import classify_reply
from ssea.services.rate_limiter import RateLimiter
from ssea.agents.execution_service import ExecutionService


@pytest.fixture
def repo(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("SSEA_DB_PATH", str(db_path))
    init_db(db_path)
    return Repository(db_path)


def test_schema_seed_and_foreign_keys(repo):
    from ssea.database.seed_test_data import seed

    ids = seed(repo.db_path)
    strategy = repo.get_strategy(ids["strategy_id"])
    assert strategy is not None
    tasks = repo.list_tasks(plan_id=ids["plan_id"])
    assert len(tasks) == 5


def test_validation_checker_passes_good_copy():
    body = (
        "Most firms are losing pipeline every week.\n\n"
        "I see this when teams rely on manual outreach.\n\n"
        "Worth a quick look?"
    )
    result = validate_copy("email", body, "Pipeline momentum slipping")
    assert result.passed


def test_validation_checker_rejects_banned_opener():
    body = "I hope this email finds you well.\n\nYou could gain efficiency.\n\nInterested?"
    result = validate_copy("email", body, "Quick question")
    assert not result.passed


def test_reply_classifier_unsubscribe_priority():
    result = classify_reply("Please unsubscribe me from this list")
    assert result["classification"] == "unsubscribe"


def test_hitl_blocks_dispatch(repo):
    from ssea.database.seed_test_data import seed

    ids = seed(repo.db_path)
    task_id = ids["task_ids"][0]
    service = ExecutionService(repo)
    with pytest.raises(PermissionError):
        import asyncio

        asyncio.run(service.dispatch_task(task_id))


def test_dashboard_requires_auth():
    from ssea.dashboard.app import create_app

    app = create_app()
    client = app.test_client()
    response = client.get("/plan")
    assert response.status_code == 401


def test_dashboard_with_auth(repo, monkeypatch):
    from ssea.database.seed_test_data import seed
    from ssea.dashboard.app import create_app

    seed(repo.db_path)
    monkeypatch.setenv("SSEA_DASHBOARD_USER", "mark")
    monkeypatch.setenv("SSEA_DASHBOARD_PASSWORD", "testpass")

    app = create_app()
    client = app.test_client()
    auth = ("mark", "testpass")
    response = client.get("/plan", auth=auth)
    assert response.status_code == 200
    assert b"Weekly Plan" in response.data


def test_create_product_route(repo, monkeypatch):
    from ssea.dashboard.app import create_app

    monkeypatch.setenv("SSEA_DASHBOARD_USER", "mark")
    monkeypatch.setenv("SSEA_DASHBOARD_PASSWORD", "testpass")
    monkeypatch.setenv("SSEA_DB_PATH", str(repo.db_path))

    app = create_app()
    client = app.test_client()
    auth = ("mark", "testpass")
    response = client.post(
        "/products/new",
        auth=auth,
        data={
            "name": "Test Product",
            "description": "Desc",
            "icp": "ICP",
            "pricing_tier": "core",
            "pricing_value": "£1000",
            "positioning": "Positioning",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    products = repo.list_products()
    assert any(p["name"] == "Test Product" for p in products)


def test_approved_task_can_dispatch_in_mock_mode(repo, monkeypatch):
    from ssea.database.seed_test_data import seed

    monkeypatch.setenv("SSEA_MCP_MODE", "mock")
    ids = seed(repo.db_path)
    task_id = ids["task_ids"][0]
    repo.approve_task(task_id)
    service = ExecutionService(repo)
    import asyncio

    result = asyncio.run(service.dispatch_task(task_id))
    assert result["status"] == "sent"


def test_duplicate_lead_suppression(repo, monkeypatch):
    from ssea.database.seed_test_data import seed

    monkeypatch.setenv("SSEA_MCP_MODE", "mock")
    ids = seed(repo.db_path)
    task_id = ids["task_ids"][0]
    repo.update_task_copy(task_id, "copy", "subject", "notes")
    with repo._conn() as conn:
        conn.execute(
            "UPDATE tasks SET lead_email = ?, status = 'sent', sent_at = datetime('now') WHERE id = ?",
            ("dup@example.com", task_id),
        )
        conn.commit()

    second_id = ids["task_ids"][1]
    with repo._conn() as conn:
        conn.execute("UPDATE tasks SET lead_email = ? WHERE id = ?", ("dup@example.com", second_id))
        conn.commit()
    repo.approve_task(second_id)

    service = ExecutionService(repo)
    import asyncio

    result = asyncio.run(service.dispatch_task(second_id))
    assert result["status"] == "skipped"


def test_copywriter_uses_expert_llm_for_email():
    from ssea.agents.copywriter_agent import CopywriterAgent

    agent = CopywriterAgent()
    assert agent._uses_expert_llm({"channel": "email", "type": "cold_email"}) is True
    assert agent._uses_expert_llm({"channel": "content", "type": "content"}) is False


def test_psychology_fallback_email():
    from ssea.agents.copywriter_agent import CopywriterAgent

    agent = CopywriterAgent()
    strategy = {
        "pain_points": [{"pain": "Slow intake", "loss_frame": "£12k/month", "cognitive_trigger": "loss aversion"}],
        "psychological_trigger_map": {"primary": "loss aversion"},
        "messaging_framework": {"hook": "Test hook", "value_props": ["Fast setup"], "cta": "Worth a look?"},
    }
    task = {"id": "t1", "channel": "email", "type": "cold_email", "target_segment": "Partners"}
    result = agent._fallback_copy(task, strategy, 1)
    assert "losing" in result["body"].lower() or "lose" in result["body"].lower()
    assert "?" in result["body"]


def test_plain_text_formatters():
    from ssea.dashboard.formatters import plain_channels, plain_pain_points

    text = plain_pain_points([{"pain": "Slow intake", "impact": "Hours lost", "loss_frame": "Losing £5k"}])
    assert "Slow intake" in text
    assert "Losing" in text
    assert "{" not in text

    channels = plain_channels([{"channel": "email", "priority": 1, "rationale": "Direct"}])
    assert "email" in channels


def test_delete_strategy(repo):
    from ssea.database.seed_test_data import seed

    ids = seed(repo.db_path)
    assert repo.delete_strategy(ids["strategy_id"])
    assert repo.get_strategy(ids["strategy_id"]) is None


def test_interested_reply_creates_followup(repo):
    import asyncio
    import uuid

    from ssea.database.seed_test_data import seed
    from ssea.mcp.mcp_client import MCPClient
    from ssea.services.interested_reply_handler import handle_interested_reply

    ids = seed(repo.db_path)
    task = repo.get_task(ids["task_ids"][0])
    result = asyncio.run(handle_interested_reply(repo, MCPClient(), task, "Tell me more"))
    followup = repo.get_task(result["followup_task_id"])
    assert followup is not None
    assert followup["type"] == "follow_up"
    assert followup["approved_by_human"] is False
