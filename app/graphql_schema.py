"""Strawberry GraphQL schema bindings — types match schema.graphql.

This file is the Python-side type definitions; the SDL in `schema.graphql`
is the source of truth for clients. Keep them in sync — see runbook.md.
"""

from datetime import datetime
from enum import Enum
from typing import Any

import strawberry

from app.engine import engine


@strawberry.enum
class WorkflowStatus(Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    ARCHIVED = "ARCHIVED"


@strawberry.enum
class RunStatus(Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@strawberry.enum
class StepType(Enum):
    HTTP = "HTTP"
    TRANSFORM = "TRANSFORM"
    BRANCH = "BRANCH"
    DELAY = "DELAY"


JSON = strawberry.scalar(
    dict[str, Any],
    serialize=lambda v: v,
    parse_value=lambda v: v,
    description="Arbitrary JSON",
)


@strawberry.type
class StepRun:
    stepIndex: int
    status: RunStatus
    startedAt: datetime
    finishedAt: datetime | None
    output: JSON | None = None
    errorMessage: str | None = None


@strawberry.type
class WorkflowRun:
    id: str
    workflowId: str
    status: RunStatus
    triggeredBy: str | None
    input: JSON | None = None
    output: JSON | None = None
    startedAt: datetime
    finishedAt: datetime | None
    stepRuns: list[StepRun]
    errorMessage: str | None = None


@strawberry.type
class Step:
    index: int
    type: StepType
    name: str
    config: JSON


@strawberry.type
class Workflow:
    id: str
    ownerId: str
    name: str
    description: str | None
    status: WorkflowStatus
    schedule: str | None
    steps: list[Step]
    createdAt: datetime
    updatedAt: datetime


@strawberry.type
class WorkflowConnection:
    items: list[Workflow]
    nextCursor: str | None


@strawberry.input
class WorkflowFilter:
    ownerId: str | None = None
    status: WorkflowStatus | None = None
    search: str | None = None


@strawberry.input
class StepInput:
    type: StepType
    name: str
    config: JSON


@strawberry.input
class WorkflowCreate:
    name: str
    ownerId: str
    description: str | None = None
    schedule: str | None = None
    steps: list[StepInput] = strawberry.field(default_factory=list)


@strawberry.input
class WorkflowUpdate:
    name: str | None = None
    description: str | None = None
    schedule: str | None = None
    steps: list[StepInput] | None = None
    status: WorkflowStatus | None = None


@strawberry.type
class Query:
    @strawberry.field
    async def workflow(self, id: str) -> Workflow | None:
        return await engine.get_workflow(id)

    @strawberry.field
    async def workflows(
        self,
        filter: WorkflowFilter | None = None,
        limit: int = 50,
        cursor: str | None = None,
    ) -> WorkflowConnection:
        items, next_cursor = await engine.list_workflows(filter, limit, cursor)
        return WorkflowConnection(items=items, nextCursor=next_cursor)

    @strawberry.field
    async def workflow_run(self, id: str) -> WorkflowRun | None:
        return await engine.get_run(id)


@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_workflow(self, input: WorkflowCreate) -> Workflow:
        return await engine.create_workflow(input)

    @strawberry.mutation
    async def trigger_run(self, workflowId: str, input: JSON | None = None) -> WorkflowRun:
        return await engine.trigger_run(workflowId, input or {})

    @strawberry.mutation
    async def cancel_run(self, runId: str) -> WorkflowRun:
        return await engine.cancel_run(runId)


schema = strawberry.Schema(query=Query, mutation=Mutation)
