from typing import List, Optional

from fastapi import HTTPException, status

from app.config import get_settings
from app.models.schemas import ApiStyle, Catalog, Command, Tool
from app.services.catalog_service import catalog_service
from app.views import serializers

ALLOWED_TOOLS = {"curl", "wget"}


class CatalogController:
    def index(self) -> Catalog:
        settings = get_settings()
        return serializers.catalog(
            project=settings.project_name,
            version=settings.version,
            categories=catalog_service.categories(),
            styles=catalog_service.styles(),
        )

    def show(self, slug: str) -> ApiStyle:
        style = catalog_service.style(slug)
        if style is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No API style with that name.")
        return serializers.style_detail(style)

    def commands(self, slug: str, tool: Optional[str]) -> List[Command]:
        if tool is not None and tool.lower() not in ALLOWED_TOOLS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Filter by curl or by wget.",
            )
        items = catalog_service.commands(slug, tool)
        if items is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No API style with that name.")
        return [Command(**item) for item in items]

    def tools(self) -> List[Tool]:
        return [serializers.tool_detail(item) for item in catalog_service.tools()]

    def tool(self, key: str) -> Tool:
        item = catalog_service.tool(key)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No tool with that name.")
        return serializers.tool_detail(item)

    def search(self, term: str):
        settings = get_settings()
        if len(term) > settings.max_query_length:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Search term is too long.",
            )
        return {"term": term, "results": catalog_service.search(term)}


catalog_controller = CatalogController()
