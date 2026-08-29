from typing import Any, Dict, List, Optional

from app.models.catalog import CATEGORIES, STYLES
from app.models.tooling import TOOLS


class CatalogService:
    def __init__(self) -> None:
        self._styles = {style["slug"]: style for style in STYLES}
        self._tools = {tool["key"]: tool for tool in TOOLS}
        self._categories = CATEGORIES

    def categories(self) -> List[Dict[str, str]]:
        return self._categories

    def styles(self) -> List[Dict[str, Any]]:
        return list(self._styles.values())

    def style(self, slug: str) -> Optional[Dict[str, Any]]:
        return self._styles.get(slug.lower())

    def tools(self) -> List[Dict[str, Any]]:
        return list(self._tools.values())

    def tool(self, key: str) -> Optional[Dict[str, Any]]:
        return self._tools.get(key.lower())

    def commands(self, slug: str, tool: Optional[str] = None) -> Optional[List[Dict[str, Any]]]:
        style = self.style(slug)
        if style is None:
            return None
        commands = style["commands"]
        if tool:
            commands = [item for item in commands if item["tool"] == tool.lower()]
        return commands

    def search(self, term: str) -> List[Dict[str, Any]]:
        needle = term.strip().lower()
        if not needle:
            return []
        found: List[Dict[str, Any]] = []
        for style in self._styles.values():
            haystack = " ".join(
                [style["name"], style["tagline"], style["description"], " ".join(style["used_for"])]
            ).lower()
            hits = [
                {"title": command["title"], "tool": command["tool"]}
                for command in style["commands"]
                if needle in command["title"].lower() or needle in command["command"].lower()
            ]
            if needle in haystack or hits:
                found.append({"slug": style["slug"], "name": style["name"], "matches": hits[:5]})
        return found


catalog_service = CatalogService()
