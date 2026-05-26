"""Delay step — sleep for N seconds before proceeding to next step.

For long delays (>5 min), production rewrites this to a scheduled wake-up
(persisted state machine) so we don't tie up worker memory. The stub just
calls asyncio.sleep — fine for short delays in tests."""

import asyncio


async def run(config: dict, ctx: dict) -> dict:
    """Sleep `config.seconds` seconds.

    Hard cap: 5 minutes per step. Longer delays MUST use a scheduled
    workflow trigger (see docs/scheduling.md).
    """
    seconds = float(config.get("seconds", 0))
    if seconds > 300:
        raise ValueError(f"delay step capped at 300s; got {seconds}")
    await asyncio.sleep(seconds)
    return {"sleptSeconds": seconds}
