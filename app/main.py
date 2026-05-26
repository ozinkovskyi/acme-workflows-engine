"""GraphQL bootstrap for acme-workflows-engine."""

from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

from app.graphql_schema import schema

app = FastAPI(
    title="Acme Workflows Engine",
    version="3.0.2",
    description="Core workflow execution engine — GraphQL API",
)

graphql_app: GraphQLRouter = GraphQLRouter(schema, path="/graphql")
app.include_router(graphql_app, prefix="")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
