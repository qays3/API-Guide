import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any, Dict, List, Optional, Tuple

from app.models.playground import (
    DEMO_BASIC_PASSWORD,
    DEMO_BASIC_USER,
    DEMO_CLIENT_ID,
    DEMO_CLIENT_SECRET,
    DEMO_INBOX,
    TICKER_SYMBOLS,
    find_post,
    store,
)
from app.services.graphql_engine import QueryError, parse, resolve_arguments, shape

TOKEN_LIFETIME = 900
TICKET_LIFETIME = 60
SCOPES = ["posts.read", "posts.write", "stream.read"]

SCHEMA_TYPES = [
    {"name": "Query", "kind": "OBJECT"},
    {"name": "Mutation", "kind": "OBJECT"},
    {"name": "Post", "kind": "OBJECT"},
    {"name": "Author", "kind": "OBJECT"},
    {"name": "Viewer", "kind": "OBJECT"},
    {"name": "ID", "kind": "SCALAR"},
    {"name": "String", "kind": "SCALAR"},
    {"name": "Int", "kind": "SCALAR"},
    {"name": "Boolean", "kind": "SCALAR"},
]


class PlaygroundError(Exception):
    def __init__(self, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status = status


class PlaygroundService:
    def posts(self, limit: int, author: Optional[str], published: Optional[bool]) -> List[Dict[str, Any]]:
        with store.lock:
            items = [dict(post) for post in store.posts]
        if author:
            items = [post for post in items if post["author"] == author]
        if published is not None:
            items = [post for post in items if post["published"] is published]
        return items[: max(1, min(limit, 50))]

    def post(self, post_id: int) -> Dict[str, Any]:
        with store.lock:
            found = find_post(store.posts, post_id)
            if found is None:
                raise PlaygroundError("No post with that identifier.", 404)
            return dict(found)

    def create_post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        title = str(payload.get("title", "")).strip()
        if not title:
            raise PlaygroundError("A post needs a title.", 422)
        record = {
            "id": 0,
            "title": title[:120],
            "body": str(payload.get("body", ""))[:400],
            "author": str(payload.get("author", "guest"))[:40],
            "tags": [str(tag)[:24] for tag in payload.get("tags", [])][:6],
            "published": bool(payload.get("published", False)),
        }
        with store.lock:
            record["id"] = store.next_post_id
            store.next_post_id += 1
            store.posts.append(record)
            if len(store.posts) > 40:
                store.posts = store.posts[-40:]
            return dict(record)

    def update_post(self, post_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
        with store.lock:
            found = find_post(store.posts, post_id)
            if found is None:
                raise PlaygroundError("No post with that identifier.", 404)
            for key in ["title", "body", "author"]:
                if key in payload:
                    found[key] = str(payload[key])[:400]
            if "published" in payload:
                found["published"] = bool(payload["published"])
            if "tags" in payload:
                found["tags"] = [str(tag)[:24] for tag in payload["tags"]][:6]
            return dict(found)

    def delete_post(self, post_id: int) -> None:
        with store.lock:
            found = find_post(store.posts, post_id)
            if found is None:
                raise PlaygroundError("No post with that identifier.", 404)
            store.posts.remove(found)

    def authors(self) -> List[Dict[str, Any]]:
        with store.lock:
            authors = [dict(author) for author in store.authors]
            for author in authors:
                author["posts_count"] = len(
                    [post for post in store.posts if post["author"] == author["name"]]
                )
        return authors

    def issue_token(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if payload.get("grant_type") != "client_credentials":
            raise PlaygroundError("This demo only implements the client credentials grant.", 400)
        if payload.get("client_id") != DEMO_CLIENT_ID or payload.get("client_secret") != DEMO_CLIENT_SECRET:
            raise PlaygroundError("The client identifier or the client secret is wrong.", 401)
        requested = str(payload.get("scope", "posts.read")).split()
        granted = [scope for scope in requested if scope in SCOPES] or ["posts.read"]
        token = "demo_" + secrets.token_hex(16)
        with store.lock:
            store.tokens[token] = {
                "scopes": granted,
                "expires_at": time.time() + TOKEN_LIFETIME,
                "subject": DEMO_CLIENT_ID,
            }
            if len(store.tokens) > 200:
                store.tokens.clear()
                store.tokens[token] = {
                    "scopes": granted,
                    "expires_at": time.time() + TOKEN_LIFETIME,
                    "subject": DEMO_CLIENT_ID,
                }
        return {
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": TOKEN_LIFETIME,
            "scope": " ".join(granted),
        }

    def identity(self, authorization: Optional[str], required_scope: Optional[str] = None) -> Dict[str, Any]:
        if not authorization or not authorization.lower().startswith("bearer "):
            raise PlaygroundError("Send Authorization: Bearer followed by a token.", 401)
        token = authorization.split(" ", 1)[1].strip()
        with store.lock:
            record = store.tokens.get(token)
            if record is None or record["expires_at"] < time.time():
                store.tokens.pop(token, None)
                raise PlaygroundError("That token is unknown or expired. Ask for a new one.", 401)
            scopes = list(record["scopes"])
            subject = record["subject"]
        if required_scope and required_scope not in scopes:
            raise PlaygroundError("The token lacks the scope " + required_scope + ".", 403)
        return {
            "subject": subject,
            "scopes": scopes,
            "role": "service account",
            "issued_by": "APIs Guide playground",
        }

    def basic_auth(self, authorization: Optional[str]) -> Dict[str, Any]:
        if not authorization or not authorization.lower().startswith("basic "):
            raise PlaygroundError("Send Authorization: Basic with a base64 user and password.", 401)
        try:
            decoded = base64.b64decode(authorization.split(" ", 1)[1]).decode("utf8")
            user, password = decoded.split(":", 1)
        except Exception:
            raise PlaygroundError("The basic credential could not be decoded.", 400)
        if not hmac.compare_digest(user, DEMO_BASIC_USER) or not hmac.compare_digest(
            password, DEMO_BASIC_PASSWORD
        ):
            raise PlaygroundError("Wrong user or password.", 401)
        return {"authenticated": True, "user": user, "scheme": "basic"}

    def echo(self, method: str, headers: Dict[str, str], body: Any, query: Dict[str, str]) -> Dict[str, Any]:
        keep = ["accept", "content-type", "user-agent", "x-event-name", "x-delivery-id", "x-hub-signature-256"]
        return {
            "method": method,
            "headers": {key: value for key, value in headers.items() if key.lower() in keep},
            "query": query,
            "body": body,
            "received_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

    def graphql(self, document: str, variables: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
        try:
            operation, selections = parse(document)
        except QueryError as error:
            return {"errors": [{"message": str(error)}]}, 400

        data: Dict[str, Any] = {}
        errors: List[Dict[str, str]] = []
        for field in selections:
            try:
                arguments = resolve_arguments(field["arguments"], variables)
                value = self._root_field(operation, field["name"], arguments)
                data[field["alias"]] = shape(value, field["selections"])
            except QueryError as error:
                errors.append({"message": str(error), "path": [field["alias"]]})
                data[field["alias"]] = None
            except PlaygroundError as error:
                errors.append({"message": error.message, "path": [field["alias"]]})
                data[field["alias"]] = None

        payload: Dict[str, Any] = {"data": data}
        if errors:
            payload["errors"] = errors
        return payload, 200

    def _root_field(self, operation: str, name: str, arguments: Dict[str, Any]) -> Any:
        if operation == "mutation":
            if name == "createPost":
                return self._decorate_post(self.create_post(arguments))
            if name == "publishPost":
                return self._decorate_post(self.update_post(int(arguments.get("id", 0)), {"published": True}))
            if name == "deletePost":
                self.delete_post(int(arguments.get("id", 0)))
                return {"__typename": "DeleteResult", "id": str(arguments.get("id")), "deleted": True}
            raise QueryError("Mutation has no field named " + name)

        if name == "posts":
            limit = int(arguments.get("limit", 10))
            author = arguments.get("author")
            return [self._decorate_post(post) for post in self.posts(limit, author, None)]
        if name == "post":
            return self._decorate_post(self.post(int(arguments.get("id", 0))))
        if name == "authors":
            return [dict(author, __typename="Author") for author in self.authors()]
        if name == "viewer":
            return {
                "__typename": "Viewer",
                "name": "playground",
                "role": "anonymous reader",
                "scopes": ["posts.read"],
            }
        if name == "__schema":
            return {"types": SCHEMA_TYPES, "queryType": {"name": "Query"}, "mutationType": {"name": "Mutation"}}
        if name == "__typename":
            return "Query"
        raise QueryError("Query has no field named " + name)

    def _decorate_post(self, post: Dict[str, Any]) -> Dict[str, Any]:
        record = dict(post)
        record["__typename"] = "Post"
        record["id"] = str(record["id"])
        record["author"] = {"__typename": "Author", "name": record["author"], "role": "writer"}
        return record

    def create_inbox(self) -> Dict[str, Any]:
        inbox_id = store.new_id("inbox")
        with store.lock:
            store.inboxes[inbox_id] = {"inbox_id": inbox_id, "created_at": time.time(), "deliveries": []}
            if len(store.inboxes) > 60:
                for key in list(store.inboxes)[:-30]:
                    if key != DEMO_INBOX:
                        store.inboxes.pop(key, None)
        return {
            "inbox_id": inbox_id,
            "path": "/api/v1/demo/webhooks/inboxes/" + inbox_id,
            "hint": "Post any JSON to that path and read it back from the deliveries path.",
        }

    def create_subscription(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        inbox_id = str(payload.get("inbox_id", DEMO_INBOX))
        with store.lock:
            if inbox_id not in store.inboxes:
                raise PlaygroundError("No inbox with that identifier.", 404)
        events = [str(item)[:40] for item in payload.get("events", ["order_created"])][:8]
        secret = str(payload.get("secret", "whsec_" + secrets.token_hex(6)))[:64]
        subscription_id = store.new_id("sub")
        record = {
            "subscription_id": subscription_id,
            "inbox_id": inbox_id,
            "events": events,
            "secret": secret,
            "active": True,
            "created_at": time.time(),
        }
        with store.lock:
            store.subscriptions[subscription_id] = record
        return dict(record)

    def subscriptions(self) -> List[Dict[str, Any]]:
        with store.lock:
            return [dict(item) for item in store.subscriptions.values()]

    def trigger_event(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        subscription_id = str(payload.get("subscription_id", "sub_demo"))
        with store.lock:
            subscription = store.subscriptions.get(subscription_id)
            if subscription is None:
                raise PlaygroundError("No subscription with that identifier.", 404)
            subscription = dict(subscription)
            event_number = store.next_event
            store.next_event += 1

        event_name = str(payload.get("event", subscription["events"][0]))[:40]
        if event_name not in subscription["events"]:
            raise PlaygroundError("That subscription does not listen for " + event_name + ".", 422)

        body = {
            "event": event_name,
            "id": "evt_" + str(event_number),
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "data": payload.get("data") or self._sample_event_data(event_name),
        }
        raw = json.dumps(body, separators=(",", ":"))
        signature = hmac.new(subscription["secret"].encode("utf8"), raw.encode("utf8"), hashlib.sha256).hexdigest()
        headers = {
            "content-type": "application/json",
            "user-agent": "APIsGuide-Playground",
            "x-event-name": event_name,
            "x-hub-signature-256": "sha256=" + signature,
            "x-timestamp": str(int(time.time())),
        }
        delivery = self._record_delivery(subscription["inbox_id"], headers, body, subscription_id)
        return {
            "delivered": True,
            "status": 202,
            "delivery": delivery,
            "signature_check": "Recompute sha256 HMAC over the raw body with the subscription secret.",
        }

    def _sample_event_data(self, event_name: str) -> Dict[str, Any]:
        samples = {
            "order_created": {"order_id": "ord_" + secrets.token_hex(3), "amount": 2599, "currency": "JOD"},
            "invoice_paid": {"invoice_id": "inv_" + secrets.token_hex(3), "amount": 4999, "currency": "JOD"},
            "post_published": {"post_id": 2, "author": "omar"},
        }
        return samples.get(event_name, {"note": "generated by the playground"})

    def deliver(self, inbox_id: str, headers: Dict[str, str], body: Any) -> Dict[str, Any]:
        keep = ["content-type", "user-agent", "x-event-name", "x-delivery-id", "x-hub-signature-256", "x-timestamp"]
        trimmed = {key: value for key, value in headers.items() if key.lower() in keep}
        delivery = self._record_delivery(inbox_id, trimmed, body, None)
        return {"accepted": True, "delivery_id": delivery["delivery_id"], "queued_work": "none, this is a demo"}

    def _record_delivery(
        self, inbox_id: str, headers: Dict[str, str], body: Any, subscription_id: Optional[str]
    ) -> Dict[str, Any]:
        with store.lock:
            inbox = store.inboxes.get(inbox_id)
            if inbox is None:
                raise PlaygroundError("No inbox with that identifier.", 404)
            delivery = {
                "delivery_id": "dlv_" + str(store.next_delivery),
                "subscription_id": subscription_id,
                "received_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "headers": headers,
                "body": body,
                "response_status": 202,
            }
            store.next_delivery += 1
            inbox["deliveries"].append(delivery)
            if len(inbox["deliveries"]) > 25:
                inbox["deliveries"] = inbox["deliveries"][-25:]
            return dict(delivery)

    def deliveries(self, inbox_id: str) -> Dict[str, Any]:
        with store.lock:
            inbox = store.inboxes.get(inbox_id)
            if inbox is None:
                raise PlaygroundError("No inbox with that identifier.", 404)
            return {"inbox_id": inbox_id, "count": len(inbox["deliveries"]), "deliveries": list(inbox["deliveries"])}

    def verify_signature(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        secret = str(payload.get("secret", ""))
        raw = payload.get("body")
        given = str(payload.get("signature", "")).replace("sha256=", "")
        if not secret or raw is None:
            raise PlaygroundError("Send a secret and the exact body you signed.", 422)
        message = raw if isinstance(raw, str) else json.dumps(raw, separators=(",", ":"))
        expected = hmac.new(secret.encode("utf8"), message.encode("utf8"), hashlib.sha256).hexdigest()
        return {
            "expected": "sha256=" + expected,
            "given": "sha256=" + given if given else None,
            "match": hmac.compare_digest(expected, given) if given else False,
            "note": "A real receiver compares these in constant time before parsing the body.",
        }

    def issue_ticket(self) -> Dict[str, Any]:
        ticket = "tkt_" + secrets.token_hex(8)
        with store.lock:
            store.tickets[ticket] = time.time() + TICKET_LIFETIME
            if len(store.tickets) > 200:
                store.tickets.clear()
                store.tickets[ticket] = time.time() + TICKET_LIFETIME
        return {
            "ticket": ticket,
            "expires_in": TICKET_LIFETIME,
            "single_use": True,
            "path": "/api/v1/demo/ws/ticker?ticket=" + ticket,
        }

    def spend_ticket(self, ticket: Optional[str]) -> bool:
        if not ticket:
            return False
        with store.lock:
            expires = store.tickets.pop(ticket, None)
        return bool(expires and expires > time.time())

    def ticker_frame(self, symbol: str, sequence: int) -> Dict[str, Any]:
        base = TICKER_SYMBOLS.get(symbol.upper(), 100.0)
        drift = ((secrets.randbelow(400) - 200) / 100.0)
        price = round(base + drift + sequence * 0.03, 2)
        return {
            "type": "tick",
            "sequence": sequence,
            "symbol": symbol.upper(),
            "price": price,
            "quantity": round(secrets.randbelow(900) / 100 + 0.5, 2),
            "sent_at": time.strftime("%H:%M:%S", time.gmtime()),
        }

    def symbols(self) -> List[str]:
        return list(TICKER_SYMBOLS.keys())


playground_service = PlaygroundService()
