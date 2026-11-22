from fastapi import FastAPI

from app.core.config import settings
from app.routers import health, observations, episodes

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
)

app.include_router(health.router)
app.include_router(observations.router, prefix="/api/v1")
app.include_router(episodes.router, prefix="/api/v1")


@app.get("/", tags=["root"])
def root():
    return {
        "message": f"{settings.app_name} is running",
        "version": settings.app_version,
        "docs": "/docs",
    }
