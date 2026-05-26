-- 001_workflows.sql
-- Canonical workflow table. The `steps` column is JSONB because step
-- shapes vary by type and migrations every time a new step type ships
-- would be silly.

CREATE TABLE workflows (
    id            TEXT PRIMARY KEY,
    owner_id      TEXT NOT NULL,
    name          TEXT NOT NULL,
    description   TEXT,
    status        TEXT NOT NULL CHECK (status IN ('DRAFT', 'ACTIVE', 'PAUSED', 'ARCHIVED')),
    schedule      TEXT,  -- cron expression OR NULL (manual-only)
    steps         JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX workflows_owner_status_idx ON workflows(owner_id, status);
CREATE INDEX workflows_status_schedule_idx ON workflows(status) WHERE schedule IS NOT NULL;
