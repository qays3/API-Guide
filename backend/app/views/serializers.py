from typing import Any, Dict, List

from app.models.schemas import ApiStyle, ApiStyleSummary, Catalog, Tool


def style_summary(style: Dict[str, Any]) -> ApiStyleSummary:
    return ApiStyleSummary(
        slug=style["slug"],
        name=style["name"],
        category=style["category"],
        tagline=style["tagline"],
        diagram=style["diagram"],
    )


def style_detail(style: Dict[str, Any]) -> ApiStyle:
    return ApiStyle(**style)


def tool_detail(tool: Dict[str, Any]) -> Tool:
    return Tool(**tool)


def catalog(
    project: str,
    version: str,
    categories: List[Dict[str, str]],
    styles: List[Dict[str, Any]],
) -> Catalog:
    return Catalog(
        project=project,
        version=version,
        categories=categories,
        styles=[style_summary(item) for item in styles],
    )
