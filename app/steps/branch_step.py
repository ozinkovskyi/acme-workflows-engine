"""Branch step — conditional execution. NOTE: actual branching of step graph
is not implemented in the stub; this just evaluates the condition and records
the decision. Real engine would skip subsequent steps based on the outcome."""


async def run(config: dict, ctx: dict) -> dict:
    """Evaluate `config.condition` against ctx and return the outcome.

    Conditions are simple equality checks for now:
      {"condition": "ctx.input.amount > 100"}
    """
    cond = config.get("condition", "true")
    # Stub: only `true`/`false` literals work. Production: a tiny CEL-like evaluator.
    result = cond.strip().lower() == "true"
    return {"condition": cond, "taken": result}
