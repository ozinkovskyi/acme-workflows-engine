"""Transform step — apply a JMESPath expression to the context."""

# In production we'd use jmespath properly; for now a tiny manual evaluator
# covers the common case of `{"set": "vars.foo", "value": "{{input.bar}}"}`.


async def run(config: dict, ctx: dict) -> dict:
    """Execute the transform step.

    Config (one of two shapes):

    1. {"set": "vars.foo", "value": "{{input.bar}}"} — copy/transform
    2. {"jmespath": "..."} — full JMESPath expression
    """
    if "set" in config:
        path = config["set"]
        value = _resolve(config["value"], ctx)
        _assign(ctx, path, value)
        return {"set": path, "value": value}

    if "jmespath" in config:
        # Stub — real impl: result = jmespath.search(expr, ctx)
        return {"jmespath": config["jmespath"], "result": None}

    raise ValueError("transform step requires `set` or `jmespath`")


def _resolve(template, ctx):
    """Resolve `{{path.to.value}}` references against ctx."""
    if not isinstance(template, str):
        return template
    if not template.startswith("{{") or not template.endswith("}}"):
        return template
    path = template[2:-2].strip()
    parts = path.split(".")
    cursor = ctx
    for p in parts:
        if isinstance(cursor, dict) and p in cursor:
            cursor = cursor[p]
        else:
            return None
    return cursor


def _assign(ctx, path, value):
    parts = path.split(".")
    cursor = ctx
    for p in parts[:-1]:
        cursor = cursor.setdefault(p, {})
    cursor[parts[-1]] = value
