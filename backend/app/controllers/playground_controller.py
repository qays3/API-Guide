from typing import Any, Dict, List, Optional

from fastapi import HTTPException

from app.services.playground_service import PlaygroundError, playground_service


def lift(error: PlaygroundError) -> HTTPException:
    return HTTPException(status_code=error.status, detail=error.message)


class PlaygroundController:
    def posts(self, limit: int, author: Optional[str], published: Optional[bool]) -> Dict[str, Any]:
        items = playground_service.posts(limit, author, published)
        return {"count": len(items), "items": items}

    def post(self, post_id: int) -> Dict[str, Any]:
        try:
            return playground_service.post(post_id)
        except PlaygroundError as error:
            raise lift(error)

    def create_post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return playground_service.create_post(payload)
        except PlaygroundError as error:
            raise lift(error)

    def update_post(self, post_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return playground_service.update_post(post_id, payload)
        except PlaygroundError as error:
            raise lift(error)

    def delete_post(self, post_id: int) -> None:
        try:
            playground_service.delete_post(post_id)
        except PlaygroundError as error:
            raise lift(error)

    def authors(self) -> Dict[str, Any]:
        items = playground_service.authors()
        return {"count": len(items), "items": items}

    def token(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return playground_service.issue_token(payload)
        except PlaygroundError as error:
            raise lift(error)

    def identity(self, authorization: Optional[str], scope: Optional[str] = None) -> Dict[str, Any]:
        try:
            return playground_service.identity(authorization, scope)
        except PlaygroundError as error:
            raise lift(error)

    def basic(self, authorization: Optional[str]) -> Dict[str, Any]:
        try:
            return playground_service.basic_auth(authorization)
        except PlaygroundError as error:
            raise lift(error)

    def echo(self, method: str, headers: Dict[str, str], body: Any, query: Dict[str, str]) -> Dict[str, Any]:
        return playground_service.echo(method, headers, body, query)

    def graphql(self, payload: Dict[str, Any]):
        document = payload.get("query")
        if not isinstance(document, str) or not document.strip():
            raise HTTPException(status_code=400, detail="Send a query field holding a GraphQL document.")
        if len(document) > 4000:
            raise HTTPException(status_code=413, detail="That document is larger than the playground allows.")
        variables = payload.get("variables") or {}
        if not isinstance(variables, dict):
            raise HTTPException(status_code=400, detail="Variables must be an object.")
        return playground_service.graphql(document, variables)

    def create_inbox(self) -> Dict[str, Any]:
        return playground_service.create_inbox()

    def create_subscription(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return playground_service.create_subscription(payload)
        except PlaygroundError as error:
            raise lift(error)

    def subscriptions(self) -> Dict[str, Any]:
        items = playground_service.subscriptions()
        return {"count": len(items), "items": items}

    def trigger(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return playground_service.trigger_event(payload)
        except PlaygroundError as error:
            raise lift(error)

    def deliver(self, inbox_id: str, headers: Dict[str, str], body: Any) -> Dict[str, Any]:
        try:
            return playground_service.deliver(inbox_id, headers, body)
        except PlaygroundError as error:
            raise lift(error)

    def deliveries(self, inbox_id: str) -> Dict[str, Any]:
        try:
            return playground_service.deliveries(inbox_id)
        except PlaygroundError as error:
            raise lift(error)

    def verify(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return playground_service.verify_signature(payload)
        except PlaygroundError as error:
            raise lift(error)

    def ticket(self) -> Dict[str, Any]:
        return playground_service.issue_ticket()

    def stream_info(self) -> Dict[str, Any]:
        return {
            "upgrade_required": True,
            "detail": "This path answers frames only after a WebSocket upgrade.",
            "symbols": playground_service.symbols(),
            "example": "ws://127.0.0.1:8000/api/v1/demo/ws/ticker?symbol=GUIDE",
        }


playground_controller = PlaygroundController()
