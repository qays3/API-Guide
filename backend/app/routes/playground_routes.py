import asyncio
import json
from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Header, Path, Query, Request, Response, WebSocket, WebSocketDisconnect

from app.controllers.playground_controller import playground_controller
from app.services.playground_service import playground_service

router = APIRouter(prefix="/demo", tags=["playground"])

INBOX_ID = Path(pattern=r"^[a-z0-9_]{3,32}$")
POST_ID = Path(ge=1, le=100000)
MAX_BODY = 8000
FRAME_LIMIT = 240
FRAME_DELAY = 0.8


def small_body(payload: Any) -> Dict[str, Any]:
    if payload is None:
        return {}
    if not isinstance(payload, dict):
        raise ValueError
    if len(json.dumps(payload)) > MAX_BODY:
        raise ValueError
    return payload


@router.get("/posts")
def list_posts(
    limit: int = Query(default=10, ge=1, le=50),
    author: Optional[str] = Query(default=None, max_length=40, pattern=r"^[a-z ]{1,40}$"),
    published: Optional[bool] = Query(default=None),
) -> Dict[str, Any]:
    return playground_controller.posts(limit, author, published)


@router.get("/posts/{post_id}")
def read_post(post_id: int = POST_ID) -> Dict[str, Any]:
    return playground_controller.post(post_id)


@router.post("/posts", status_code=201)
def create_post(payload: Dict[str, Any] = Body(default_factory=dict)) -> Dict[str, Any]:
    return playground_controller.create_post(small_body(payload))


@router.patch("/posts/{post_id}")
def patch_post(post_id: int = POST_ID, payload: Dict[str, Any] = Body(default_factory=dict)) -> Dict[str, Any]:
    return playground_controller.update_post(post_id, small_body(payload))


@router.put("/posts/{post_id}")
def put_post(post_id: int = POST_ID, payload: Dict[str, Any] = Body(default_factory=dict)) -> Dict[str, Any]:
    return playground_controller.update_post(post_id, small_body(payload))


@router.delete("/posts/{post_id}", status_code=204, response_class=Response)
def remove_post(post_id: int = POST_ID) -> Response:
    playground_controller.delete_post(post_id)
    return Response(status_code=204)


@router.get("/authors")
def list_authors() -> Dict[str, Any]:
    return playground_controller.authors()


@router.post("/oauth/token")
def issue_token(payload: Dict[str, Any] = Body(default_factory=dict)) -> Dict[str, Any]:
    return playground_controller.token(small_body(payload))


@router.get("/me")
def read_me(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    return playground_controller.identity(authorization)


@router.get("/posts/private/all")
def read_private(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    identity = playground_controller.identity(authorization, "posts.read")
    return {"viewer": identity, "items": playground_service.posts(50, None, False)}


@router.get("/basic-auth")
def read_basic(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    return playground_controller.basic(authorization)


@router.get("/status/{code}")
def echo_status(code: int = Path(ge=200, le=599)) -> Response:
    body = json.dumps({"status": code, "note": "The playground answered with the code you asked for."})
    return Response(content=body, status_code=code, media_type="application/json")


@router.post("/echo")
async def echo(request: Request) -> Dict[str, Any]:
    raw = await request.body()
    if len(raw) > MAX_BODY:
        raise ValueError
    try:
        body = json.loads(raw or b"{}")
    except json.JSONDecodeError:
        body = raw.decode("utf8", "replace")
    return playground_controller.echo(
        request.method, dict(request.headers), body, dict(request.query_params)
    )


@router.post("/graphql")
def run_graphql(payload: Dict[str, Any] = Body(default_factory=dict)) -> Response:
    result, status = playground_controller.graphql(small_body(payload))
    return Response(content=json.dumps(result), status_code=status, media_type="application/json")


@router.get("/graphql")
def run_graphql_get(
    query: str = Query(min_length=2, max_length=2000),
    variables: Optional[str] = Query(default=None, max_length=2000),
) -> Response:
    parsed = json.loads(variables) if variables else {}
    result, status = playground_controller.graphql({"query": query, "variables": parsed})
    return Response(content=json.dumps(result), status_code=status, media_type="application/json")


@router.post("/webhooks/inboxes", status_code=201)
def create_inbox() -> Dict[str, Any]:
    return playground_controller.create_inbox()


@router.post("/webhooks/subscriptions", status_code=201)
def create_subscription(payload: Dict[str, Any] = Body(default_factory=dict)) -> Dict[str, Any]:
    return playground_controller.create_subscription(small_body(payload))


@router.get("/webhooks/subscriptions")
def list_subscriptions() -> Dict[str, Any]:
    return playground_controller.subscriptions()


@router.post("/webhooks/events", status_code=202)
def trigger_event(payload: Dict[str, Any] = Body(default_factory=dict)) -> Dict[str, Any]:
    return playground_controller.trigger(small_body(payload))


@router.post("/webhooks/inboxes/{inbox_id}", status_code=202)
async def deliver(request: Request, inbox_id: str = INBOX_ID) -> Dict[str, Any]:
    raw = await request.body()
    if len(raw) > MAX_BODY:
        raise ValueError
    try:
        body = json.loads(raw or b"{}")
    except json.JSONDecodeError:
        body = raw.decode("utf8", "replace")
    return playground_controller.deliver(inbox_id, dict(request.headers), body)


@router.get("/webhooks/inboxes/{inbox_id}/deliveries")
def read_deliveries(inbox_id: str = INBOX_ID) -> Dict[str, Any]:
    return playground_controller.deliveries(inbox_id)


@router.post("/webhooks/verify")
def verify_signature(payload: Dict[str, Any] = Body(default_factory=dict)) -> Dict[str, Any]:
    return playground_controller.verify(small_body(payload))


@router.post("/ws/tickets", status_code=201)
def issue_ticket() -> Dict[str, Any]:
    return playground_controller.ticket()


@router.get("/ws/ticker")
def ticker_info() -> Response:
    body = json.dumps(playground_controller.stream_info())
    return Response(content=body, status_code=426, media_type="application/json")


@router.get("/ws/echo")
def echo_info() -> Response:
    body = json.dumps(
        {
            "upgrade_required": True,
            "detail": "Send frames after a WebSocket upgrade and this path returns them.",
        }
    )
    return Response(content=body, status_code=426, media_type="application/json")


@router.websocket("/ws/ticker")
async def ticker_socket(websocket: WebSocket) -> None:
    symbol = websocket.query_params.get("symbol", "GUIDE")[:8]
    ticket = websocket.query_params.get("ticket")
    await websocket.accept()

    accepted = playground_service.spend_ticket(ticket) if ticket else None
    if ticket and not accepted:
        await websocket.send_text(json.dumps({"type": "error", "detail": "That ticket is unknown or spent."}))
        await websocket.close(code=1008)
        return

    await websocket.send_text(
        json.dumps(
            {
                "type": "open",
                "symbol": symbol.upper(),
                "credential": "ticket" if ticket else "public demo",
                "interval_seconds": FRAME_DELAY,
                "note": "Send any text frame and the stream will answer it.",
            }
        )
    )

    sequence = 0
    try:
        while sequence < FRAME_LIMIT:
            sequence += 1
            try:
                incoming = await asyncio.wait_for(websocket.receive_text(), timeout=FRAME_DELAY)
                if incoming.strip().lower() == "close":
                    await websocket.send_text(json.dumps({"type": "bye", "sequence": sequence}))
                    await websocket.close(code=1000)
                    return
                await websocket.send_text(
                    json.dumps({"type": "reply", "sequence": sequence, "you_sent": incoming[:200]})
                )
            except asyncio.TimeoutError:
                await websocket.send_text(json.dumps(playground_service.ticker_frame(symbol, sequence)))
        await websocket.close(code=1000)
    except WebSocketDisconnect:
        return


@router.websocket("/ws/echo")
async def echo_socket(websocket: WebSocket) -> None:
    await websocket.accept()
    await websocket.send_text(json.dumps({"type": "open", "detail": "Every frame you send comes back."}))
    received = 0
    try:
        while received < 50:
            message = await websocket.receive_text()
            received += 1
            if message.strip().lower() == "close":
                await websocket.close(code=1000)
                return
            await websocket.send_text(json.dumps({"type": "echo", "sequence": received, "frame": message[:400]}))
        await websocket.close(code=1000)
    except WebSocketDisconnect:
        return
