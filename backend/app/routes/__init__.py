from fastapi import APIRouter, FastAPI

from app.config import get_settings
from app.routes.catalog_routes import router as catalog_router
from app.routes.health_routes import router as health_router
from app.routes.playground_routes import router as playground_router


def register_routes(app: FastAPI) -> None:
    settings = get_settings()
    api = APIRouter(prefix=settings.api_prefix)
    api.include_router(health_router)
    api.include_router(catalog_router)
    api.include_router(playground_router)
    app.include_router(api)
