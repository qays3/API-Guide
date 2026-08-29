from typing import List, Optional

from fastapi import APIRouter, Path, Query

from app.controllers.catalog_controller import catalog_controller
from app.models.schemas import ApiStyle, Catalog, Command, Tool

router = APIRouter(tags=["catalog"])

SLUG = Path(pattern=r"^[a-z]{2,20}$")
TOOL_KEY = Path(pattern=r"^[a-z]{2,10}$")


@router.get("/catalog", response_model=Catalog)
def read_catalog() -> Catalog:
    return catalog_controller.index()


@router.get("/styles", response_model=Catalog)
def read_styles() -> Catalog:
    return catalog_controller.index()


@router.get("/styles/{slug}", response_model=ApiStyle)
def read_style(slug: str = SLUG) -> ApiStyle:
    return catalog_controller.show(slug)


@router.get("/styles/{slug}/commands", response_model=List[Command])
def read_commands(
    slug: str = SLUG,
    tool: Optional[str] = Query(default=None, pattern=r"^(curl|wget)$"),
) -> List[Command]:
    return catalog_controller.commands(slug, tool)


@router.get("/tools", response_model=List[Tool])
def read_tools() -> List[Tool]:
    return catalog_controller.tools()


@router.get("/tools/{key}", response_model=Tool)
def read_tool(key: str = TOOL_KEY) -> Tool:
    return catalog_controller.tool(key)


@router.get("/search")
def search(term: str = Query(min_length=2, max_length=64, pattern=r"^[\w .:/@+-]+$")) -> dict:
    return catalog_controller.search(term)
