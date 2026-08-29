from fastapi import APIRouter

from app.controllers.health_controller import health_controller

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    return health_controller.status()
