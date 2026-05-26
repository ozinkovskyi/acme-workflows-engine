"""The workflow execution engine.

For now this is a stub that exercises the public interface — production
loads workflows from Postgres and executes them via the step runners in
`app/steps/`. Async by design: every workflow run is a coroutine that
schedules step coroutines and waits on them.
"""

from datetime import datetime
from typing import Any
from uuid import uuid4

from app.steps import branch_step, delay_step, http_step, transform_step


# In-memory store for the stub. Real engine reads from Postgres.
_workflows: dict[str, dict[str, Any]] = {}
_runs: dict[str, dict[str, Any]] = {}


class Engine:
    """Coordinates workflow lifecycle + run execution."""

    async def get_workflow(self, workflow_id: str) -> Any | None:
        return _workflows.get(workflow_id)

    async def list_workflows(self, filter, limit, cursor):
        items = list(_workflows.values())
        if filter and filter.ownerId:
            items = [w for w in items if w["ownerId"] == filter.ownerId]
        if filter and filter.status:
            items = [w for w in items if w["status"] == filter.status.value]
        items = items[:limit]
        return items, None

    async def get_run(self, run_id: str) -> Any | None:
        return _runs.get(run_id)

    async def create_workflow(self, input) -> Any:
        wid = f"wf_{uuid4().hex[:12]}"
        wf = {
            "id": wid,
            "ownerId": input.ownerId,
            "name": input.name,
            "description": input.description,
            "status": "DRAFT",
            "schedule": input.schedule,
            "steps": [
                {"index": i, "type": s.type.value, "name": s.name, "config": s.config}
                for i, s in enumerate(input.steps)
            ],
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
        }
        _workflows[wid] = wf
        return wf

    async def trigger_run(self, workflow_id: str, input: dict[str, Any]) -> Any:
        wf = _workflows.get(workflow_id)
        if not wf:
            raise ValueError("workflow not found")

        run_id = f"run_{uuid4().hex[:12]}"
        run = {
            "id": run_id,
            "workflowId": workflow_id,
            "status": "QUEUED",
            "triggeredBy": f"manual:{wf['ownerId']}",
            "input": input,
            "startedAt": datetime.utcnow(),
            "finishedAt": None,
            "stepRuns": [],
            "errorMessage": None,
            "output": None,
        }
        _runs[run_id] = run
        # In production: enqueue to Celery/RQ. Stub executes synchronously.
        await self._execute(run, wf)
        return run

    async def cancel_run(self, run_id: str) -> Any:
        run = _runs.get(run_id)
        if not run:
            raise ValueError("run not found")
        if run["status"] in ("SUCCEEDED", "FAILED", "CANCELLED"):
            return run  # terminal — idempotent no-op
        run["status"] = "CANCELLED"
        run["finishedAt"] = datetime.utcnow()
        return run

    async def _execute(self, run, wf) -> None:
        run["status"] = "RUNNING"
        ctx: dict[str, Any] = {"input": run["input"], "vars": {}}

        try:
            for step in wf["steps"]:
                result = await self._run_step(step, ctx)
                run["stepRuns"].append(result)
                if result["status"] == "FAILED":
                    run["status"] = "FAILED"
                    run["errorMessage"] = result["errorMessage"]
                    run["finishedAt"] = datetime.utcnow()
                    return
            run["status"] = "SUCCEEDED"
            run["output"] = ctx.get("vars")
        except Exception as exc:
            run["status"] = "FAILED"
            run["errorMessage"] = str(exc)
        finally:
            run["finishedAt"] = datetime.utcnow()

    async def _run_step(self, step, ctx) -> dict[str, Any]:
        runners = {
            "HTTP": http_step.run,
            "TRANSFORM": transform_step.run,
            "BRANCH": branch_step.run,
            "DELAY": delay_step.run,
        }
        runner = runners.get(step["type"])
        if not runner:
            return self._step_failure(step, f"unknown step type {step['type']}")

        started = datetime.utcnow()
        try:
            output = await runner(step["config"], ctx)
            return {
                "stepIndex": step["index"],
                "status": "SUCCEEDED",
                "startedAt": started,
                "finishedAt": datetime.utcnow(),
                "output": output,
                "errorMessage": None,
            }
        except Exception as exc:
            return self._step_failure(step, str(exc), started)

    def _step_failure(self, step, msg, started=None):
        return {
            "stepIndex": step["index"],
            "status": "FAILED",
            "startedAt": started or datetime.utcnow(),
            "finishedAt": datetime.utcnow(),
            "output": None,
            "errorMessage": msg,
        }


engine = Engine()
