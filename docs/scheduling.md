# Scheduling

Workflows can fire on a cron schedule via the `schedule` field. The scheduler runs continuously; every minute it scans for workflows due to fire and triggers a run.

## Schedule format

Standard 5-field cron expressions:

```
*/5 * * * *      # every 5 minutes
0 9 * * MON      # 9am every Monday
0 0 1 * *        # midnight on the 1st of every month
```

Timezone is always UTC. Per-user timezone support is on the roadmap but not built.

## Leader election

Only ONE engine instance runs the scheduler at any time — otherwise we'd double-fire every scheduled run. Leader election uses a Redis lock with TTL:

```python
redis.set("workflows:scheduler:leader", instance_id, nx=True, ex=90)
```

The leader renews this lock every 30s. If the lock expires (leader crashed), the next instance to try `SET NX` wins.

## What happens on a scheduled fire

1. Scheduler reads workflows with `status=ACTIVE AND schedule IS NOT NULL`.
2. For each, it computes the next fire time using `croniter`.
3. If the next fire is in the upcoming 60s window, it calls `engine.trigger_run(workflow_id, input={})`.
4. The triggered run uses `triggeredBy="schedule:<cron>"`.

## Catch-up policy

If the scheduler is down for 5 minutes and a workflow was due to fire every minute, we **do NOT** catch up — we fire ONCE on the next scheduler tick. The trade-off:

- Pro: a backed-up scheduler doesn't suddenly fire 5× of every scheduled workflow when it recovers.
- Con: scheduled runs can be skipped silently. The dashboard surfaces missed runs (`expected vs actual` chart).

If catch-up is critical for your use case, build it INTO the workflow itself (e.g. an HTTP step that checks "did this run today?" and exits early if so).

## Limits

- Minimum schedule interval: 1 minute. Faster intervals require a different trigger model (a long-running workflow with internal DELAY steps).
- Maximum concurrent scheduled runs across the cluster: 1000. Above this we queue.
