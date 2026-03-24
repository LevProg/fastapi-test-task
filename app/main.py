from fastapi import FastAPI

from app.api.routes.activities import router as activities_router
from app.api.routes.buildings import router as buildings_router
from app.api.routes.organizations import router as organizations_router
from app.core.config import settings

openapi_tags = [
    {
        "name": "buildings",
        "description": "Buildings directory and access to organizations registered inside each building.",
    },
    {
        "name": "activities",
        "description": "Activity catalog endpoints, including flat and tree representations.",
    },
    {
        "name": "organizations",
        "description": "Organization search and organization card endpoints.",
    },
    {
        "name": "service",
        "description": "Technical service endpoints used for health monitoring.",
    },
]

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "REST API for organizations directory with buildings and activity tree. "
        "All endpoints require header X-API-Key."
    ),
    openapi_tags=openapi_tags,
)

app.include_router(buildings_router, prefix=settings.api_prefix)
app.include_router(activities_router, prefix=settings.api_prefix)
app.include_router(organizations_router, prefix=settings.api_prefix)


@app.get(
    "/health",
    tags=["service"],
    summary="Healthcheck",
    description="Returns service status and can be used by orchestration or monitoring systems.",
    responses={200: {"description": "Service is available."}},
)
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
