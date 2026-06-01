-- SSEA database schema (PRD-SSA-001 v2.0 / TDR TASK-01)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS products (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    icp TEXT NOT NULL,
    pricing_tier TEXT NOT NULL CHECK (pricing_tier IN ('entry', 'core', 'premium')),
    pricing_value TEXT NOT NULL,
    positioning TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS strategies (
    id TEXT PRIMARY KEY,
    product_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'active', 'archived')),
    pain_points TEXT NOT NULL DEFAULT '[]',
    channels TEXT NOT NULL DEFAULT '[]',
    messaging_framework TEXT NOT NULL DEFAULT '{}',
    psychological_trigger_map TEXT NOT NULL DEFAULT '{}',
    research_summary TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    last_reviewed_at TEXT,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_one_active_strategy_per_product
ON strategies(product_id)
WHERE status = 'active';

CREATE TABLE IF NOT EXISTS tactical_plans (
    id TEXT PRIMARY KEY,
    strategy_id TEXT NOT NULL,
    week_commencing TEXT NOT NULL,
    tasks_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'planned' CHECK (status IN ('planned', 'in_progress', 'complete')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (strategy_id) REFERENCES strategies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    plan_id TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('cold_email', 'linkedin_dm', 'follow_up', 'content', 'qualification')),
    channel TEXT NOT NULL CHECK (channel IN ('email', 'linkedin', 'content')),
    target_segment TEXT NOT NULL,
    subject_line TEXT,
    copy TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'sent', 'replied', 'bounced', 'rejected')),
    approved_by_human INTEGER NOT NULL DEFAULT 0,
    validation_passed INTEGER,
    validation_notes TEXT,
    sequence_position INTEGER DEFAULT 1,
    lead_email TEXT,
    scheduled_at TEXT,
    sent_at TEXT,
    approved_at TEXT,
    rejection_note TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (plan_id) REFERENCES tactical_plans(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_tasks_plan_status ON tasks(plan_id, status);
CREATE INDEX IF NOT EXISTS idx_tasks_approval ON tasks(approved_by_human, status);

CREATE TABLE IF NOT EXISTS performance_metrics (
    id TEXT PRIMARY KEY,
    plan_id TEXT NOT NULL,
    week_commencing TEXT NOT NULL,
    emails_sent INTEGER NOT NULL DEFAULT 0,
    open_rate REAL NOT NULL DEFAULT 0.0,
    reply_rate REAL NOT NULL DEFAULT 0.0,
    meetings_booked INTEGER NOT NULL DEFAULT 0,
    close_rate REAL NOT NULL DEFAULT 0.0,
    revenue_pipeline REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (plan_id) REFERENCES tactical_plans(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reply_events (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    channel TEXT NOT NULL CHECK (channel IN ('email', 'linkedin')),
    raw_reply TEXT NOT NULL,
    classification TEXT NOT NULL CHECK (
        classification IN ('interested', 'not_interested', 'unsubscribe', 'ooo', 'bounce', 'unclear')
    ),
    classified_by TEXT NOT NULL DEFAULT 'monitor_agent',
    classified_at TEXT NOT NULL DEFAULT (datetime('now')),
    actioned INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_reply_events_classification ON reply_events(classification);

CREATE TABLE IF NOT EXISTS lead_enrichment (
    id TEXT PRIMARY KEY,
    lead_email TEXT NOT NULL,
    company_name TEXT,
    company_size TEXT,
    sector TEXT,
    linkedin_url TEXT,
    recent_news TEXT,
    enriched_at TEXT,
    source TEXT CHECK (source IN ('perplexity', 'apollo', 'hunter', 'manual')),
    suppressed INTEGER NOT NULL DEFAULT 0,
    suppression_reason TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_lead_enrichment_email ON lead_enrichment(lead_email);

CREATE TABLE IF NOT EXISTS adaptation_recommendations (
    id TEXT PRIMARY KEY,
    strategy_id TEXT NOT NULL,
    failure_type TEXT NOT NULL CHECK (failure_type IN ('structural', 'psychological', 'content')),
    diagnosis TEXT NOT NULL,
    specific_fix TEXT NOT NULL,
    rewrite_instruction TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'modified', 'rejected')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (strategy_id) REFERENCES strategies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS notification_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    notification_type TEXT NOT NULL,
    payload TEXT NOT NULL,
    delivered INTEGER NOT NULL DEFAULT 0,
    error_message TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    details TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
