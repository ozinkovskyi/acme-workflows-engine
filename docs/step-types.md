# Step types

The workflow engine ships with 4 built-in step types. Custom steps live in `app/steps/` — adding a new one means adding a module + registering it in `engine.py:_run_step`.

## HTTP

Fires an outbound HTTP request. The response is added to the run's context under `ctx.steps[<index>]`.

```json
{
  "type": "HTTP",
  "name": "fetch user",
  "config": {
    "url": "https://api.acmeworkflow.example/v1/users/{{input.userId}}",
    "method": "GET",
    "headers": {"Authorization": "Bearer {{vars.token}}"},
    "timeoutSeconds": 30
  }
}
```

**Important**: timeout caps at 60s. Long-polling steps MUST use DELAY + a follow-up trigger instead.

## TRANSFORM

Maps/reshapes data in the context. Two forms:

```json
// Form 1: set a value
{"type": "TRANSFORM", "name": "extract id", "config": {"set": "vars.id", "value": "{{steps.0.body.id}}"}}

// Form 2: JMESPath expression (future)
{"type": "TRANSFORM", "name": "filter", "config": {"jmespath": "data[?status=='active'].id"}}
```

## BRANCH

Conditional execution. Currently stub-only (just records the decision); future will skip subsequent steps based on the outcome.

```json
{
  "type": "BRANCH",
  "name": "skip if test",
  "config": {"condition": "input.env == 'test'"}
}
```

## DELAY

Pauses the run. Hard-capped at 300s per step. For longer waits, use the workflow `schedule` field with a `@delayed` cron expression.

```json
{
  "type": "DELAY",
  "name": "wait for upstream",
  "config": {"seconds": 30}
}
```

## Adding a custom step type

1. Create `app/steps/<name>_step.py` with an `async def run(config, ctx) -> dict` function.
2. Register it in `app/engine.py:_run_step:runners`.
3. Add the enum value to `schema.graphql:StepType` and `app/graphql_schema.py:StepType`.
4. Document the config shape here.
5. Bump the package version (steps are part of the public contract — backward-compat matters).

## Step parallelism (next major)

Future v4.0 will support parallel step execution via `Promise.all`-style fan-out — steps marked `parallel: true` run concurrently when they have no inter-step dependencies. Requires step-runner refactor; see backlog.
