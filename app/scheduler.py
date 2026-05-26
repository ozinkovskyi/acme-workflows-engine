"""Cron-based workflow scheduler.

One instance per cluster owns the scheduler at any time (leader election
via Redis SETNX lock with TTL). Every minute it scans for workflows with
a `schedule` field due to fire, and triggers a run.
"""

import asyncio
from datetime import datetime, timedelta

from croniter import croniter

from app.engine import engine

LEADER_LOCK_KEY = "workflows:scheduler:leader"
LEADER_LOCK_TTL = 90  # seconds — renewed every 30s by the leader


async def run_scheduler_loop(redis_url: str, instance_id: str) -> None:
    """Outer loop — tries to become leader, runs the tick if successful."""
    while True:
        won = await _try_acquire_leadership(redis_url, instance_id)
        if won:
            await _tick()
        await asyncio.sleep(60)


async def _try_acquire_leadership(redis_url: str, instance_id: str) -> bool:
    # Stub — production: redis.set(LEADER_LOCK_KEY, instance_id, nx=True, ex=LEADER_LOCK_TTL)
    return True  # always-leader for local dev


async def _tick() -> None:
    """Find workflows with cron schedules due to fire in the next minute and trigger them."""
    now = datetime.utcnow()
    next_minute = now + timedelta(minutes=1)

    # In production: SELECT id, schedule FROM workflows WHERE status='ACTIVE' AND schedule IS NOT NULL.
    # For now, stub returns []
    candidates: list[tuple[str, str]] = []

    for workflow_id, schedule_expr in candidates:
        cron = croniter(schedule_expr, now)
        next_fire = cron.get_next(datetime)
        if next_fire <= next_minute:
            await engine.trigger_run(workflow_id, input={})
