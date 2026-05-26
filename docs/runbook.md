# Workflows engine runbook

## Common incidents

### A scheduled workflow stopped firing

**Symptom**: user reports their hourly workflow hasn't fired in 6 hours.

**Response**:
1. Confirm the workflow exists and is `ACTIVE`: GraphQL `workflow(id:...)` query.
2. Confirm the `schedule` is parsable: `python -c "from croniter import croniter; print(croniter('<expr>', datetime.now()).get_next())"`.
3. Check the scheduler leader: `redis-cli GET workflows:scheduler:leader`. If it points at a dead pod, the lock will expire within 90s and a new leader takes over.
4. Check the missed-runs metric (`workflows_scheduled_missed_total` in Prometheus). If non-zero, escalate to oncall — the scheduler IS leadering but not firing.

### Step failures spike on one step type

**Symptom**: HTTP step failure rate jumps from 0.1% to 30%.

**Response**:
1. Check the failure log group for the specific upstream URL pattern.
2. Most common: upstream service outage. Page their oncall.
3. Second most common: a popular workflow's HTTP step points at a URL that started returning 500s. Look at the workflow's `lastRun.errorMessage` for clues.
4. We DO NOT retry HTTP step failures automatically — workflows must opt in via their own branching logic.

### Workflow run stuck in `RUNNING`

**Symptom**: `workflow_run.status='RUNNING'` for >24h.

**Response**:
1. Almost certainly a crashed worker mid-run. Workers don't persist intermediate step state today (P0 backlog item).
2. Manually flip to FAILED: `UPDATE workflow_runs SET status='FAILED', finished_at=now(), error_message='worker crash' WHERE id=...`.
3. Notify the user via support if their workflow was important.

## Schema

See `app/db/migrations/`:
- `001_workflows.sql`
- `002_workflow_runs.sql`

## Keeping schema.graphql in sync with strawberry types

The SDL file `schema.graphql` is the source of truth for client codegen. The strawberry types in `app/graphql_schema.py` must match. We check this in CI:

```bash
strawberry export-schema app.graphql_schema:schema > /tmp/generated.graphql
diff /tmp/generated.graphql schema.graphql
```

When you add a new field/type, update BOTH files.

## SLO

- 99% of `triggerRun` mutations complete within 500ms (p99). Steps may take longer; the mutation just enqueues.
- 99.5% of scheduled fires happen within 60s of their nominal time.
- 99.95% uptime monthly.
