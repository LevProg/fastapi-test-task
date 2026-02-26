from fastapi import FastAPI

from app.api.routes.activities import router as activities_router
from app.api.routes.buildings import router as buildings_router
from app.api.routes.organizations import router as organizations_router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "REST API for organizations directory with buildings and activity tree. "
        "All endpoints require header X-API-Key."
    ),
)

app.include_router(buildings_router, prefix=settings.api_prefix)
app.include_router(activities_router, prefix=settings.api_prefix)
app.include_router(organizations_router, prefix=settings.api_prefix)


@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
