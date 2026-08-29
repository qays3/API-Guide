import secrets
import threading
import time
from typing import Any, Dict, List, Optional

DEMO_CLIENT_ID = "guide"
DEMO_CLIENT_SECRET = "guide_secret"
DEMO_BASIC_USER = "guide"
DEMO_BASIC_PASSWORD = "s3cret"
DEMO_INBOX = "demo"
DEMO_SUBSCRIPTION = "sub_demo"
DEMO_SECRET = "whsec_demo_secret"

SEED_POSTS: List[Dict[str, Any]] = [
    {
        "id": 1,
        "title": "Reading an API from the terminal",
        "body": "Every style in this guide answers a plain HTTP request first.",
        "author": "maya",
        "tags": ["curl", "rest"],
        "published": True,
    },
    {
        "id": 2,
        "title": "Shaping a payload with GraphQL",
        "body": "Ask for three fields and three fields is what the resolver returns.",
        "author": "omar",
        "tags": ["graphql", "schema"],
        "published": True,
    },
    {
        "id": 3,
        "title": "Signing a webhook body",
        "body": "The digest covers the raw bytes, never the parsed object.",
        "author": "lina",
        "tags": ["webhooks", "hmac"],
        "published": False,
    },
    {
        "id": 4,
        "title": "Holding a socket open",
        "body": "After the upgrade the channel carries frames in both directions.",
        "author": "maya",
        "tags": ["websockets", "frames"],
        "published": True,
    },
]

SEED_AUTHORS: List[Dict[str, Any]] = [
    {"name": "maya", "role": "platform engineer", "city": "Amman"},
    {"name": "omar", "role": "schema owner", "city": "Beirut"},
    {"name": "lina", "role": "security engineer", "city": "Cairo"},
]

TICKER_SYMBOLS: Dict[str, float] = {
    "GUIDE": 128.40,
    "REST": 64.15,
    "GQL": 210.75,
    "SOCK": 12.60,
}


class Store:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        self.posts: List[Dict[str, Any]] = [dict(post) for post in SEED_POSTS]
        self.authors: List[Dict[str, Any]] = [dict(author) for author in SEED_AUTHORS]
        self.next_post_id: int = 5
        self.tokens: Dict[str, Dict[str, Any]] = {}
        self.tickets: Dict[str, float] = {}
        self.inboxes: Dict[str, Dict[str, Any]] = {
            DEMO_INBOX: {"inbox_id": DEMO_INBOX, "created_at": time.time(), "deliveries": []}
        }
        self.subscriptions: Dict[str, Dict[str, Any]] = {
            DEMO_SUBSCRIPTION: {
                "subscription_id": DEMO_SUBSCRIPTION,
                "inbox_id": DEMO_INBOX,
                "events": ["order_created", "invoice_paid", "post_published"],
                "secret": DEMO_SECRET,
                "active": True,
                "created_at": time.time(),
            }
        }
        self.next_delivery: int = 1
        self.next_event: int = 1041

    def new_id(self, prefix: str) -> str:
        return prefix + "_" + secrets.token_hex(4)


store = Store()


def find_post(posts: List[Dict[str, Any]], post_id: int) -> Optional[Dict[str, Any]]:
    for post in posts:
        if post["id"] == post_id:
            return post
    return None
