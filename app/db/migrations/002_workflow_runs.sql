-- 002_workflow_runs.sql

CREATE TABLE workflow_runs (
    id              TEXT PRIMARY KEY,
    workflow_id     TEXT NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
    status          TEXT NOT NULL CHECK (status IN ('QUEUED', 'RUNNING', 'SUCCEEDED', 'FAILED', 'CANCELLED')),
    triggered_by    TEXT,  -- "manual:<userId>" or "schedule:<cron>"
    input           JSONB,
    output          JSONB,
    step_runs       JSONB NOT NULL DEFAULT '[]'::jsonb,
    error_message   TEXT,
    started_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at     TIMESTAMPTZ
);

CREATE INDEX workflow_runs_workflow_started_idx ON workflow_runs(workflow_id, started_at DESC);
CREATE INDEX workflow_runs_status_started_idx ON workflow_runs(status, started_at DESC);
