# acme-workflows-engine

The core workflow execution engine for the Acme Workflow platform. Owns workflow definitions + workflow runs. Exposes GraphQL (NOT REST — admin-ui and a future power-user query interface need flexible introspection).

## Architecture

```
acme-api-gateway     ──HTTP──► acme-workflows-engine ──HTTP──► acme-auth-svc (verify ownership)
acme-admin-ui        ──GraphQL──►                    ──SQS──► acme-notifications-svc (on run failure)
```

## Quickstart

```bash
pip install -r requirements.txt
python -m app.main
```

Listens on `:4003`. Required env:
- `DATABASE_URL` — Postgres
- `REDIS_URL` — for scheduler distributed lock
- `AUTH_SVC_URL`
- `NOTIFICATIONS_QUEUE_URL`

## Docs

- [Step types](./docs/step-types.md) — built-in step catalog (http, transform, branch, delay)
- [Scheduling](./docs/scheduling.md) — cron-based scheduling, leader election
- [Runbook](./docs/runbook.md) — schema, common incidents

Full platform docs: [acme-docs](https://github.com/ozinkovskyi/acme-docs)
