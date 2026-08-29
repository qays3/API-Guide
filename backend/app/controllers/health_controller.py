from app.config import get_settings


class HealthController:
    def status(self) -> dict:
        settings = get_settings()
        return {"status": "ok", "project": settings.project_name, "version": settings.version}


health_controller = HealthController()
