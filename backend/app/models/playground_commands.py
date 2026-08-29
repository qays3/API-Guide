from typing import Any, Dict, List

BASE = "http://127.0.0.1:8000/api/v1/demo"

REST_LOCAL: List[Dict[str, Any]] = [
    {
        "tool": "curl",
        "title": "List the posts held by this app",
        "intent": "Read the fake collection that the backend keeps in memory.",
        "command": (
            'curl --silent --show-error \\\n'
            '  --get "' + BASE + '/posts" \\\n'
            '  --data-urlencode "limit=3" \\\n'
            '  --header "Accept: application/json"'
        ),
        "retrieves": "A count and three post objects created by the playground.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Read one post",
        "intent": "Address a single record by its identifier.",
        "command": 'curl --silent --show-error "' + BASE + '/posts/2"',
        "retrieves": "The post with identifier 2, or 404 once you delete it.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Create a post",
        "intent": "Send JSON and read the record the server assigns an identifier to.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/posts" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"title":"Written from the terminal","body":"curl made this row","author":"maya","published":true}\''
        ),
        "retrieves": "Status 201 and the stored record with its new identifier.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Patch a post",
        "intent": "Change one field and leave the rest untouched.",
        "command": (
            'curl --silent --show-error --request PATCH "' + BASE + '/posts/3" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"published":true}\''
        ),
        "retrieves": "The updated record with published set to true.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Delete a post",
        "intent": "Remove a record and read the empty answer.",
        "command": 'curl --silent --show-error --request DELETE "' + BASE + '/posts/4"',
        "retrieves": "Status 204 with no body. Run it twice and the second call answers 404.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Ask for an access token",
        "intent": "Run the client credentials grant against the playground identity endpoint.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/oauth/token" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"grant_type":"client_credentials","client_id":"guide","client_secret":"guide_secret","scope":"posts.read"}\''
        ),
        "retrieves": "An access token, its lifetime and its scope. The terminal remembers it as TOKEN.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Call a protected route with the token",
        "intent": "Send the bearer credential and read the identity it maps to.",
        "command": (
            'curl --silent --show-error "' + BASE + '/me" \\\n'
            '  --header "Authorization: Bearer $TOKEN"'
        ),
        "retrieves": "The subject and the granted scopes, or 401 when no token was issued yet.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Use a scope the token must carry",
        "intent": "Read the unpublished drafts, which the route guards with a scope check.",
        "command": (
            'curl --silent --show-error "' + BASE + '/posts/private/all" \\\n'
            '  --header "Authorization: Bearer $TOKEN"'
        ),
        "retrieves": "The drafts when the token carries posts.read, otherwise 403.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Basic authentication",
        "intent": "Let curl build the basic header from a user and a password.",
        "command": 'curl --silent --show-error --user "guide:s3cret" "' + BASE + '/basic-auth"',
        "retrieves": "A confirmation object, or 401 when the pair is wrong.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Ask for a failure",
        "intent": "Make the server answer any status code so you can test your error path.",
        "command": 'curl --silent --show-error --include "' + BASE + '/status/503"',
        "retrieves": "Status 503 with a small JSON body.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "List the posts",
        "intent": "Print the collection to standard output.",
        "command": (
            'wget --quiet --output-document=- \\\n'
            '  "' + BASE + '/posts?limit=2"'
        ),
        "retrieves": "Two post objects and the total count.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Create a post",
        "intent": "Send a JSON body with an explicit method.",
        "command": (
            'wget --quiet --method=POST \\\n'
            '  --header="Content-Type: application/json" \\\n'
            '  --body-data=\'{"title":"Written by wget","body":"same store, other client","author":"omar"}\' \\\n'
            '  --output-document=- "' + BASE + '/posts"'
        ),
        "retrieves": "Status 201 and the created record.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Ask for a token",
        "intent": "Run the same grant from wget and keep the token for the next call.",
        "command": (
            'wget --quiet --method=POST \\\n'
            '  --header="Content-Type: application/json" \\\n'
            '  --body-data=\'{"grant_type":"client_credentials","client_id":"guide","client_secret":"guide_secret","scope":"posts.read"}\' \\\n'
            '  --output-document=- "' + BASE + '/oauth/token"'
        ),
        "retrieves": "The token payload. The terminal stores it as TOKEN.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Send the bearer token",
        "intent": "Attach the credential as a header.",
        "command": (
            'wget --quiet --header="Authorization: Bearer $TOKEN" \\\n'
            '  --output-document=- "' + BASE + '/me"'
        ),
        "retrieves": "The identity behind the token.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Keep the body of a failure",
        "intent": "Read the error payload instead of discarding it.",
        "command": (
            'wget --content-on-error --quiet --output-document=- \\\n'
            '  "' + BASE + '/status/404"'
        ),
        "retrieves": "The JSON body that came with the 404.",
        "runnable": True,
    },
]

GRAPHQL_LOCAL: List[Dict[str, Any]] = [
    {
        "tool": "curl",
        "title": "Query posts with variables",
        "intent": "Send a named operation and let the server shape the answer.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/graphql" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"query":"query Feed($limit: Int) { posts(limit: $limit) { id title author { name } } }","variables":{"limit":2}}\''
        ),
        "retrieves": "Two posts carrying only the three fields the query asked for.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Read one post and its author",
        "intent": "Traverse a relation in a single round trip.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/graphql" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"query":"{ post(id: 1) { id title tags published author { name role } } }"}\''
        ),
        "retrieves": "The post plus the nested author object.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Run a mutation",
        "intent": "Write a record and read the payload the mutation returns.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/graphql" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"query":"mutation { createPost(title: \\"Made by a mutation\\", body: \\"one round trip\\", author: \\"lina\\") { id title author { name } } }"}\''
        ),
        "retrieves": "The created post, shaped by the selection set.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Ask for a field that does not exist",
        "intent": "See how a graph reports a mistake without failing the whole transport.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/graphql" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"query":"{ posts(limit: 1) { id colour } }"}\''
        ),
        "retrieves": "A data object with a null field plus an errors array explaining why.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Introspect the playground schema",
        "intent": "Discover the types this endpoint exposes.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/graphql" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"query":"{ __schema { queryType { name } types { name kind } } }"}\''
        ),
        "retrieves": "The type map used by the resolvers.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Query over GET",
        "intent": "Put the document in the query string so the answer can be cached.",
        "command": (
            'curl --silent --show-error --get "' + BASE + '/graphql" \\\n'
            '  --data-urlencode "query={ authors { name role posts_count } }"'
        ),
        "retrieves": "Every author with how many posts they own.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Query posts",
        "intent": "Post a document from wget and print the shaped answer.",
        "command": (
            'wget --quiet --method=POST \\\n'
            '  --header="Content-Type: application/json" \\\n'
            '  --body-data=\'{"query":"{ posts(limit: 2) { id title published } }"}\' \\\n'
            '  --output-document=- "' + BASE + '/graphql"'
        ),
        "retrieves": "Two posts with three fields each.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Query with variables",
        "intent": "Keep the document stable and change only the values.",
        "command": (
            'wget --quiet --method=POST \\\n'
            '  --header="Content-Type: application/json" \\\n'
            '  --body-data=\'{"query":"query ByAuthor($who: String) { posts(author: $who) { id title } }","variables":{"who":"maya"}}\' \\\n'
            '  --output-document=- "' + BASE + '/graphql"'
        ),
        "retrieves": "Only the posts written by maya.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Introspection to a file",
        "intent": "Store the schema so a generator can read it later.",
        "command": (
            'wget --quiet --method=POST \\\n'
            '  --header="Content-Type: application/json" \\\n'
            '  --body-data=\'{"query":"{ __schema { types { name kind } } }"}\' \\\n'
            '  --output-document=- "' + BASE + '/graphql"'
        ),
        "retrieves": "The full type list of the playground graph.",
        "runnable": True,
    },
]

WEBHOOKS_LOCAL: List[Dict[str, Any]] = [
    {
        "tool": "curl",
        "title": "Create an inbox to receive events",
        "intent": "Ask the app for a receiving address, the same step you take on a hosted inbox.",
        "command": 'curl --silent --show-error --request POST "' + BASE + '/webhooks/inboxes"',
        "retrieves": "An inbox identifier and its path. The terminal remembers it as INBOX.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Register a subscription",
        "intent": "Tell the provider which events to send, where to send them and which secret to sign with.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/webhooks/subscriptions" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"inbox_id":"$INBOX","events":["order_created","invoice_paid"],"secret":"whsec_my_secret"}\''
        ),
        "retrieves": "The subscription record. The terminal remembers it as SUBSCRIPTION.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Fire an event",
        "intent": "Ask the provider side to build a fake event, sign it and deliver it to your inbox.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/webhooks/events" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"subscription_id":"$SUBSCRIPTION","event":"order_created"}\''
        ),
        "retrieves": "The delivery record with the signature header the receiver must verify.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Read what the inbox received",
        "intent": "Play the receiver and inspect the stored deliveries.",
        "command": 'curl --silent --show-error "' + BASE + '/webhooks/inboxes/$INBOX/deliveries"',
        "retrieves": "Every delivery with its headers, its body and the status your endpoint returned.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Deliver by hand",
        "intent": "Act as the provider yourself and post a signed looking event straight to the inbox.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/webhooks/inboxes/$INBOX" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --header "X-Event-Name: post_published" \\\n'
            '  --header "X-Hub-Signature-256: sha256=0000000000000000000000000000000000000000000000000000000000000000" \\\n'
            '  --data \'{"event":"post_published","id":"evt_manual","data":{"post_id":2}}\''
        ),
        "retrieves": "Status 202 and the delivery identifier the inbox assigned.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Verify a signature",
        "intent": "Send the secret and the exact body and compare the digest the receiver expects.",
        "command": (
            'curl --silent --show-error --request POST "' + BASE + '/webhooks/verify" \\\n'
            '  --header "Content-Type: application/json" \\\n'
            '  --data \'{"secret":"whsec_my_secret","body":{"event":"order_created"},"signature":"sha256=deadbeef"}\''
        ),
        "retrieves": "The expected digest, the one you sent and whether they match.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "List the subscriptions",
        "intent": "Check which hooks exist before you debug a missing event.",
        "command": 'curl --silent --show-error "' + BASE + '/webhooks/subscriptions"',
        "retrieves": "Every subscription with its events and its inbox.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Create an inbox",
        "intent": "Same first step from wget.",
        "command": (
            'wget --quiet --method=POST --output-document=- \\\n'
            '  "' + BASE + '/webhooks/inboxes"'
        ),
        "retrieves": "The inbox identifier, stored by the terminal as INBOX.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Deliver an event",
        "intent": "Post an event body to the inbox path.",
        "command": (
            'wget --quiet --method=POST \\\n'
            '  --header="Content-Type: application/json" \\\n'
            '  --header="X-Event-Name: order_created" \\\n'
            '  --body-data=\'{"event":"order_created","id":"evt_wget","data":{"amount":1999}}\' \\\n'
            '  --output-document=- "' + BASE + '/webhooks/inboxes/$INBOX"'
        ),
        "retrieves": "Status 202 and the delivery identifier.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Read the deliveries",
        "intent": "Pull the inbox log to disk or to the screen.",
        "command": (
            'wget --quiet --output-document=- \\\n'
            '  "' + BASE + '/webhooks/inboxes/$INBOX/deliveries"'
        ),
        "retrieves": "The stored deliveries in the order they arrived.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Fire an event through the provider",
        "intent": "Let the app sign the body for you and watch it land.",
        "command": (
            'wget --quiet --method=POST \\\n'
            '  --header="Content-Type: application/json" \\\n'
            '  --body-data=\'{"subscription_id":"sub_demo","event":"invoice_paid"}\' \\\n'
            '  --output-document=- "' + BASE + '/webhooks/events"'
        ),
        "retrieves": "A signed delivery placed in the shared demo inbox.",
        "runnable": True,
    },
]

WEBSOCKETS_LOCAL: List[Dict[str, Any]] = [
    {
        "tool": "curl",
        "title": "Mint a stream ticket",
        "intent": "Trade nothing for a short lived one use credential over plain HTTP.",
        "command": 'curl --silent --show-error --request POST "' + BASE + '/ws/tickets"',
        "retrieves": "A ticket valid for sixty seconds. The terminal remembers it as TICKET.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Open the price stream with the ticket",
        "intent": "Spend the ticket at the handshake and read the frames as they arrive.",
        "command": 'curl --no-buffer "ws://127.0.0.1:8000/api/v1/demo/ws/ticker?symbol=GUIDE&ticket=$TICKET"',
        "retrieves": "An open frame, then a tick frame roughly every second until you stop it.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Open the public stream",
        "intent": "Connect with no credential at all and watch the same feed.",
        "command": 'curl --no-buffer "ws://127.0.0.1:8000/api/v1/demo/ws/ticker?symbol=SOCK"',
        "retrieves": "Tick frames for the SOCK symbol with price, quantity and sequence.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Send a frame and read the reply",
        "intent": "Push text into the channel, which proves the flow runs both ways.",
        "command": (
            'curl --no-buffer --data "hello from the browser terminal" \\\n'
            '  "ws://127.0.0.1:8000/api/v1/demo/ws/echo"'
        ),
        "retrieves": "An open frame, then the same text returned as an echo frame.",
        "runnable": True,
    },
    {
        "tool": "curl",
        "title": "Read the handshake by hand",
        "intent": "Send the upgrade headers to the same path and watch the switch happen.",
        "command": (
            'curl --include --no-buffer --http1.1 \\\n'
            '  --header "Connection: Upgrade" \\\n'
            '  --header "Upgrade: websocket" \\\n'
            '  --header "Sec-WebSocket-Version: 13" \\\n'
            '  --header "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \\\n'
            '  "http://127.0.0.1:8000/api/v1/demo/ws/ticker?symbol=REST"'
        ),
        "retrieves": "The 101 answer followed by the first frames of the stream.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Prove that wget stops at the door",
        "intent": "Send a plain request to a socket path and read the refusal.",
        "command": (
            'wget --content-on-error --quiet --output-document=- \\\n'
            '  "' + BASE + '/ws/ticker"'
        ),
        "retrieves": "Status 426 with a note that the path answers only after an upgrade.",
        "runnable": True,
    },
    {
        "tool": "wget",
        "title": "Fetch the ticket for a socket client",
        "intent": "Use wget for the HTTPS half and hand the ticket to something that speaks frames.",
        "command": (
            'wget --quiet --method=POST --output-document=- \\\n'
            '  "' + BASE + '/ws/tickets"'
        ),
        "retrieves": "The ticket and the path to use it on.",
        "runnable": True,
    },
]

LOCAL_COMMANDS: Dict[str, List[Dict[str, Any]]] = {
    "rest": REST_LOCAL,
    "graphql": GRAPHQL_LOCAL,
    "webhooks": WEBHOOKS_LOCAL,
    "websockets": WEBSOCKETS_LOCAL,
}
