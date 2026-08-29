from typing import Any, Dict, List

from app.models.playground_commands import LOCAL_COMMANDS

CATEGORIES: List[Dict[str, str]] = [
    {
        "key": "request_response",
        "name": "Request and Response",
        "note": "The client opens the connection, asks once, reads the answer and the exchange ends.",
    },
    {
        "key": "event_driven",
        "name": "Real Time and Event Driven",
        "note": "The server or the peer speaks first, either by calling you back or by holding an open channel.",
    },
]

REST: Dict[str, Any] = {
    "slug": "rest",
    "name": "REST API",
    "category": "request_response",
    "tagline": "Resources addressed by URL, moved with plain HTTP verbs.",
    "description": (
        "REST treats every piece of data as a resource that lives at its own address. The client picks the "
        "address, picks the verb that matches the intent, and the server answers with a representation of "
        "that resource, almost always JSON. Each call carries everything the server needs to understand it, "
        "so the server keeps no session in memory between calls and any instance behind a load balancer can "
        "serve any request. Caching, proxies, retries and command line tools all work because the semantics "
        "live in the HTTP layer itself."
    ),
    "used_for": [
        "Public product APIs where a stable URL surface matters more than payload shaping",
        "Create, read, update and delete work over records in a database",
        "File upload and download where HTTP already solves ranges, resume and content negotiation",
        "Service to service calls inside a platform that already speaks HTTP",
        "Anything that benefits from HTTP caching at the edge",
    ],
    "strengths": [
        "Cacheable by URL with ETag and Last Modified",
        "Every proxy, gateway and browser understands it",
        "Trivial to reproduce and debug from a terminal",
        "Stateless design scales horizontally with no sticky sessions",
    ],
    "tradeoffs": [
        "Fixed response shapes lead to over fetching and under fetching",
        "Rich screens often need several round trips",
        "Versioning is a design decision you must make early",
    ],
    "live_endpoints": [
        {"name": "JSONPlaceholder", "url": "https://jsonplaceholder.typicode.com", "auth": "none"},
        {"name": "GitHub REST", "url": "https://api.github.com", "auth": "bearer token optional"},
        {"name": "httpbin", "url": "https://httpbin.org", "auth": "basic and bearer demos"},
    ],
    "http": {
        "transport": "HTTP 1.1, HTTP 2 or HTTP 3 over TLS, one request per exchange",
        "methods": ["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        "request_headers": [
            "Accept: application/json",
            "Content-Type: application/json",
            "Authorization: Bearer TOKEN",
            "If None Match: ETAG",
            "Accept Encoding: gzip, br",
            "Idempotency Key: UUID",
        ],
        "response_headers": [
            "Content-Type",
            "ETag",
            "Cache-Control",
            "Location",
            "Link for pagination",
            "Retry After",
            "X RateLimit Remaining",
        ],
        "status_codes": [
            {"code": "200", "meaning": "Read succeeded and the body holds the representation"},
            {"code": "201", "meaning": "Resource created and Location points at it"},
            {"code": "204", "meaning": "Succeeded with no body, common for delete"},
            {"code": "304", "meaning": "Cached copy is still fresh, no body sent"},
            {"code": "400", "meaning": "The request itself is malformed"},
            {"code": "401", "meaning": "No valid credential was presented"},
            {"code": "403", "meaning": "Credential is valid but lacks the right scope"},
            {"code": "404", "meaning": "No resource at that address"},
            {"code": "409", "meaning": "Conflict with the current state of the resource"},
            {"code": "422", "meaning": "Syntax is fine, the values fail validation"},
            {"code": "429", "meaning": "Rate limit reached, read Retry After"},
            {"code": "500", "meaning": "The server failed while handling a valid request"},
        ],
        "sample_request": (
            "GET /posts?userId=1&_limit=2 HTTP/1.1\n"
            "Host: jsonplaceholder.typicode.com\n"
            "Accept: application/json\n"
            "Accept Encoding: gzip\n"
            "User Agent: APIsGuide/1.0"
        ),
        "sample_response": (
            "HTTP/1.1 200 OK\n"
            "Content-Type: application/json; charset=utf8\n"
            "Cache-Control: max age=43200\n"
            "ETag: W/\"3f8a\"\n\n"
            "[\n"
            "  { \"userId\": 1, \"id\": 1, \"title\": \"sunt aut facere\", \"body\": \"quia et suscipit\" },\n"
            "  { \"userId\": 1, \"id\": 2, \"title\": \"qui est esse\", \"body\": \"est rerum tempore\" }\n"
            "]"
        ),
    },
    "auth": {
        "summary": (
            "Authentication proves who is calling. Authorization decides what that caller may touch. REST "
            "carries both in the Authorization header, and the server maps the token to an identity and to a "
            "set of scopes before it ever reaches your handler."
        ),
        "schemes": [
            {"name": "Bearer token", "header": "Authorization: Bearer TOKEN", "note": "Opaque token or signed JWT, the common default"},
            {"name": "Basic", "header": "Authorization: Basic BASE64", "note": "User and password joined by a colon, only over TLS"},
            {"name": "API key", "header": "X Api Key: KEY", "note": "Simple machine credential, no user identity attached"},
            {"name": "Mutual TLS", "header": "client certificate", "note": "Identity proved at the transport layer"},
            {"name": "Request signing", "header": "Authorization: SIGNATURE", "note": "Signed date, path and body digest, used by cloud providers"},
        ],
        "oauth_flows": [
            {
                "name": "Authorization code with PKCE",
                "when": "A user signs in through a browser and grants access to an app",
                "steps": "App sends the user to the authorize endpoint with a code challenge, the user consents, the app swaps the returned code plus verifier for an access token and a refresh token.",
            },
            {
                "name": "Client credentials",
                "when": "One backend calls another with no user present",
                "steps": "The service posts its client id and client secret to the token endpoint and receives a short lived access token.",
            },
            {
                "name": "Device code",
                "when": "Input limited devices such as a television or a command line tool",
                "steps": "The device shows a user code, the user approves it on a phone, the device polls the token endpoint until it receives a token.",
            },
            {
                "name": "Refresh token",
                "when": "The access token expired and the user is not present",
                "steps": "The app posts the refresh token to the token endpoint and receives a fresh access token, ideally with rotation.",
            },
        ],
        "authorization": [
            "Scopes bound to the token, for example repo:read or orders:write",
            "Role based access checked per route",
            "Attribute based rules that compare the token subject against the record owner",
            "Never trust the client to filter, always filter inside the query",
        ],
        "hardening": [
            "Reject any request that is not TLS",
            "Keep access tokens short lived and rotate refresh tokens",
            "Never place a secret in the URL because proxies and logs keep it",
            "Read credentials from an environment variable so shell history stays clean",
            "Return 401 for a missing credential and 403 for a valid credential without the scope",
        ],
    },
    "commands": [
        {
            "tool": "curl",
            "title": "Read a collection with a filter",
            "intent": "Fetch the posts that belong to one user and print the JSON body only.",
            "command": r"""curl --silent --show-error --get "https://jsonplaceholder.typicode.com/posts" --data-urlencode "userId=1" --data-urlencode "_limit=2" --header "Accept: application/json" """,
            "retrieves": "A JSON array of post objects.",
        },
        {
            "tool": "curl",
            "title": "Read one resource and keep the headers",
            "intent": "Save the body to a file while printing the status line and the response headers.",
            "command": r"""curl --silent --show-error --dump-header headers.txt --output repo.json "https://api.github.com/repos/curl/curl" --header "Accept: application/vnd.github+json" --header "User-Agent: APIsGuide/1.0" """,
            "retrieves": "repo.json holds the repository object, headers.txt holds ETag and rate limit counters.",
        },
        {
            "tool": "curl",
            "title": "Create a resource with a JSON body",
            "intent": "Send a POST and read the created representation back.",
            "command": r"""curl --silent --show-error --request POST "https://jsonplaceholder.typicode.com/posts" --header "Content-Type: application/json" --data '{"title":"APIs Guide","body":"created from curl","userId":1}'""",
            "retrieves": "The created object with the id assigned by the server, status 201.",
        },
        {
            "tool": "curl",
            "title": "Update part of a resource",
            "intent": "Patch a single field without sending the whole record.",
            "command": r"""curl --silent --show-error --request PATCH "https://jsonplaceholder.typicode.com/posts/1" --header "Content-Type: application/json" --data '{"title":"patched title"}'""",
            "retrieves": "The updated representation of post 1.",
        },
        {
            "tool": "curl",
            "title": "Delete a resource and print only the status",
            "intent": "Discard the body and write the numeric status code to standard output.",
            "command": r"""curl --silent --output /dev/null --write-out "%{http_code}\n" --request DELETE "https://jsonplaceholder.typicode.com/posts/1" """,
            "retrieves": "The status code, 200 on this test API and 204 on most real ones.",
        },
        {
            "tool": "curl",
            "title": "Bearer token from the environment",
            "intent": "Call an authenticated endpoint without pasting the secret into the shell history.",
            "command": r"""export GITHUB_TOKEN="paste_your_token_here"
curl --silent --show-error "https://api.github.com/user" --header "Authorization: Bearer $GITHUB_TOKEN" --header "Accept: application/vnd.github+json" --header "User-Agent: APIsGuide/1.0" """,
            "retrieves": "The profile of the account that owns the token.",
        },
        {
            "tool": "curl",
            "title": "Basic authentication",
            "intent": "Send a user and a password using the built in basic scheme.",
            "command": r"""curl --silent --show-error --user "guide:s3cret" "https://httpbin.org/basic-auth/guide/s3cret" """,
            "retrieves": "A JSON object confirming the user was authenticated.",
        },
        {
            "tool": "curl",
            "title": "OAuth client credentials token",
            "intent": "Exchange a client id and secret for an access token, then call the resource.",
            "command": r"""ACCESS_TOKEN=$(curl --silent --request POST "https://id.example.com/oauth2/token" \
  --header "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "grant_type=client_credentials" \
  --data-urlencode "client_id=$CLIENT_ID" \
  --data-urlencode "client_secret=$CLIENT_SECRET" \
  --data-urlencode "scope=orders.read" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

curl --silent --show-error "https://api.example.com/orders" --header "Authorization: Bearer $ACCESS_TOKEN" """,
            "retrieves": "An access token first, then the protected collection.",
        },
        {
            "tool": "curl",
            "title": "Conditional read with ETag",
            "intent": "Ask the server to answer 304 when nothing changed.",
            "command": r"""ETAG=$(curl --silent --head "https://api.github.com/repos/curl/curl" --header "User-Agent: APIsGuide/1.0" | grep -i "^etag:" | cut -d " " -f2 | tr -d "\r")
curl --silent --show-error --write-out "%{http_code}\n" --output /dev/null "https://api.github.com/repos/curl/curl" --header "If-None-Match: $ETAG" --header "User-Agent: APIsGuide/1.0" """,
            "retrieves": "304 when the cached copy is still valid, which costs no body transfer.",
        },
        {
            "tool": "curl",
            "title": "Retry, timeout and compression",
            "intent": "Survive a flaky endpoint and ask for a compressed body.",
            "command": r"""curl --silent --show-error --location --compressed --retry 4 --retry-delay 2 --retry-connrefused --connect-timeout 5 --max-time 30 "https://httpbin.org/gzip" """,
            "retrieves": "The decompressed JSON body after following redirects.",
        },
        {
            "tool": "curl",
            "title": "Upload a file as multipart form data",
            "intent": "Send a real file plus a text field in one request.",
            "command": r"""printf "sample payload\n" > notes.txt
curl --silent --show-error --request POST "https://httpbin.org/post" --form "file=@notes.txt;type=text/plain" --form "label=guide" """,
            "retrieves": "An echo object listing the uploaded file and the form field.",
        },
        {
            "tool": "curl",
            "title": "Timing and transfer report",
            "intent": "Measure where the time goes for one call.",
            "command": r"""curl --silent --output /dev/null --write-out "dns:%{time_namelookup}s tls:%{time_appconnect}s ttfb:%{time_starttransfer}s total:%{time_total}s size:%{size_download}B code:%{http_code}\n" "https://api.github.com/rate_limit" """,
            "retrieves": "A one line report of resolution, handshake, first byte and total time.",
        },
        {
            "tool": "wget",
            "title": "Read one resource to standard output",
            "intent": "Quiet fetch that prints only the JSON body.",
            "command": r"""wget --quiet --output-document=- "https://jsonplaceholder.typicode.com/posts/1" """,
            "retrieves": "A single post object.",
        },
        {
            "tool": "wget",
            "title": "Read with headers and save to a file",
            "intent": "Print the server response headers while writing the body to disk.",
            "command": r"""wget --server-response --header="Accept: application/vnd.github+json" --header="User-Agent: APIsGuide/1.0" --output-document=repo.json "https://api.github.com/repos/curl/curl" """,
            "retrieves": "repo.json plus the full header trace on standard error.",
        },
        {
            "tool": "wget",
            "title": "Create a resource",
            "intent": "Send a POST body with an explicit method.",
            "command": r"""wget --quiet --method=POST --header="Content-Type: application/json" --body-data='{"title":"APIs Guide","body":"created from wget","userId":1}' --output-document=- "https://jsonplaceholder.typicode.com/posts" """,
            "retrieves": "The created object echoed by the server.",
        },
        {
            "tool": "wget",
            "title": "Send a bearer token",
            "intent": "Authenticate with a token held in an environment variable.",
            "command": r"""wget --quiet --header="Authorization: Bearer $GITHUB_TOKEN" --header="User-Agent: APIsGuide/1.0" --output-document=- "https://api.github.com/user" """,
            "retrieves": "The authenticated user profile.",
        },
        {
            "tool": "wget",
            "title": "Basic authentication",
            "intent": "Use the built in credential flags instead of building the header by hand.",
            "command": r"""wget --quiet --user=guide --password=s3cret --auth-no-challenge --output-document=- "https://httpbin.org/basic-auth/guide/s3cret" """,
            "retrieves": "A confirmation object from httpbin.",
        },
        {
            "tool": "wget",
            "title": "Keep the body of an error response",
            "intent": "Read the JSON error payload that wget normally throws away.",
            "command": r"""wget --content-on-error --quiet --output-document=- "https://httpbin.org/status/404" """,
            "retrieves": "The error body instead of an empty file.",
        },
        {
            "tool": "wget",
            "title": "Retry policy and timeouts",
            "intent": "Retry a failing endpoint with a growing wait and a hard time budget.",
            "command": r"""wget --tries=5 --waitretry=3 --retry-connrefused --timeout=20 --dns-timeout=5 --connect-timeout=5 --read-timeout=15 --output-document=- "https://httpbin.org/status/503" """,
            "retrieves": "The final response after the retry budget is spent.",
        },
        {
            "tool": "wget",
            "title": "Compression, redirects and cookies",
            "intent": "Follow redirects, accept a compressed body and persist a cookie jar.",
            "command": r"""wget --compression=auto --max-redirect=5 --save-cookies=jar.txt --keep-session-cookies --load-cookies=jar.txt --quiet --output-document=- "https://httpbin.org/cookies/set?guide=1" """,
            "retrieves": "The cookie state after the redirect chain, stored in jar.txt.",
        },
        {
            "tool": "wget",
            "title": "Download a binary with resume",
            "intent": "Fetch a large file and continue after an interrupted transfer.",
            "command": r"""wget --continue --progress=bar:force --output-document=curl_release.tar.gz "https://curl.se/download/curl-8.5.0.tar.gz" """,
            "retrieves": "The archive on disk, resumed from the byte where it stopped.",
        },
    ],
    "diagram": "rest",
}

GRAPHQL: Dict[str, Any] = {
    "slug": "graphql",
    "name": "GraphQL",
    "category": "request_response",
    "tagline": "One endpoint, one typed schema, the client declares the exact shape it wants.",
    "description": (
        "GraphQL replaces a wide surface of URLs with a single endpoint and a typed schema. The client sends "
        "a query document that names the fields it needs, and the server walks the schema, runs a resolver for "
        "each field and returns a JSON object shaped exactly like the query. Reads are queries, writes are "
        "mutations, and long lived pushes are subscriptions carried over WebSockets. Because the contract is "
        "the schema rather than the route table, a mobile screen and a dashboard can ask the same endpoint for "
        "very different amounts of data without any new backend work."
    ),
    "used_for": [
        "Screens that would otherwise need many REST calls stitched together",
        "Mobile clients on slow links that must keep payloads small",
        "A gateway in front of several internal services that presents one graph",
        "Rapidly changing frontends where waiting for a new backend route is the bottleneck",
        "Strongly typed clients generated straight from the schema",
    ],
    "strengths": [
        "The client controls the payload, so over fetching disappears",
        "Introspection gives you documentation and tooling for free",
        "One round trip can traverse deeply related records",
        "Deprecating a field is cheaper than deprecating a whole route",
    ],
    "tradeoffs": [
        "HTTP caching by URL no longer applies out of the box",
        "A deep query can be expensive, so depth and complexity limits are mandatory",
        "Errors usually arrive with status 200 inside an errors array",
        "File uploads and rate limiting need extra conventions",
    ],
    "live_endpoints": [
        {"name": "Countries graph", "url": "https://countries.trevorblades.com/graphql", "auth": "none"},
        {"name": "GitHub GraphQL", "url": "https://api.github.com/graphql", "auth": "bearer token required"},
        {"name": "SpaceX launches", "url": "https://spacex-production.up.railway.app/", "auth": "none"},
    ],
    "http": {
        "transport": "HTTP POST to a single endpoint, plus WebSockets when subscriptions are used",
        "methods": ["POST", "GET"],
        "request_headers": [
            "Content-Type: application/json",
            "Accept: application/json",
            "Authorization: Bearer TOKEN",
            "X Apollo Operation Name: OperationName",
        ],
        "response_headers": ["Content-Type", "X RateLimit Remaining", "Cache-Control usually no store"],
        "status_codes": [
            {"code": "200", "meaning": "The document ran, check the errors array before trusting data"},
            {"code": "400", "meaning": "The query failed to parse or failed validation against the schema"},
            {"code": "401", "meaning": "The token is missing or expired"},
            {"code": "403", "meaning": "The token cannot read the requested field"},
            {"code": "413", "meaning": "The document is larger than the server allows"},
            {"code": "429", "meaning": "Query cost budget exhausted"},
        ],
        "sample_request": (
            "POST /graphql HTTP/1.1\n"
            "Host: countries.trevorblades.com\n"
            "Content-Type: application/json\n\n"
            "{\n"
            "  \"query\": \"query Country($code: ID!) { country(code: $code) { name capital currency } }\",\n"
            "  \"variables\": { \"code\": \"JO\" },\n"
            "  \"operationName\": \"Country\"\n"
            "}"
        ),
        "sample_response": (
            "HTTP/1.1 200 OK\n"
            "Content-Type: application/json\n\n"
            "{\n"
            "  \"data\": {\n"
            "    \"country\": { \"name\": \"Jordan\", \"capital\": \"Amman\", \"currency\": \"JOD\" }\n"
            "  }\n"
            "}"
        ),
    },
    "auth": {
        "summary": (
            "GraphQL carries the same Authorization header as REST, but authorization moves down to the field "
            "level. One query can touch a public field and a private field in the same document, so the check "
            "belongs inside each resolver rather than at the entry point."
        ),
        "schemes": [
            {"name": "Bearer token", "header": "Authorization: Bearer TOKEN", "note": "The default for hosted graphs"},
            {"name": "API key", "header": "X Api Key: KEY", "note": "Common for managed gateways"},
            {"name": "Session cookie", "header": "Cookie: session=VALUE", "note": "Same origin apps, needs CSRF defence"},
            {"name": "Connection payload", "header": "connectionParams over WebSockets", "note": "How subscriptions pass the token"},
        ],
        "oauth_flows": [
            {
                "name": "Authorization code with PKCE",
                "when": "A browser or mobile client acts for a signed in user",
                "steps": "The token returned by the identity provider is attached to every graph call and mapped to a viewer object inside the context.",
            },
            {
                "name": "Client credentials",
                "when": "A backend job queries the graph with no user",
                "steps": "The service obtains a machine token and the graph resolves a service principal with its own field permissions.",
            },
            {
                "name": "Personal access token",
                "when": "Scripts and terminals, as used by the GitHub graph",
                "steps": "The token carries fixed scopes and is sent as a bearer credential on every request.",
            },
        ],
        "authorization": [
            "Field level guards inside resolvers, never only at the gateway",
            "Scope to field mapping so a token without a scope sees null and an error entry",
            "Query cost analysis and a maximum depth to stop hostile documents",
            "Disable introspection in production if the schema itself is sensitive",
            "Persisted queries so only approved documents may run",
        ],
        "hardening": [
            "Cap the document size and the alias count",
            "Set a timeout per resolver, not only per request",
            "Batch loaders to avoid the N plus one query problem",
            "Return a generic error message and keep the stack trace in the log",
        ],
    },
    "commands": [
        {
            "tool": "curl",
            "title": "Query with variables",
            "intent": "Send a named operation with a variables object and read the shaped result.",
            "command": r"""curl --silent --show-error --request POST "https://countries.trevorblades.com/graphql" --header "Content-Type: application/json" --data '{"query":"query Country($code: ID!) { country(code: $code) { name capital currency emoji } }","variables":{"code":"JO"},"operationName":"Country"}'""",
            "retrieves": "A data object holding the name, capital, currency and flag of Jordan.",
        },
        {
            "tool": "curl",
            "title": "Query stored in a file",
            "intent": "Keep long documents readable by sending the body from disk.",
            "command": r"""cat > query.json <<'JSON'
{"query":"{ continent(code: \"AS\") { name countries { code name capital } } }"}
JSON
curl --silent --show-error --request POST "https://countries.trevorblades.com/graphql" --header "Content-Type: application/json" --data @query.json""",
            "retrieves": "Every country in Asia with its code and capital in one round trip.",
        },
        {
            "tool": "curl",
            "title": "Query over GET",
            "intent": "Use a URL encoded query when the server allows reads over GET, which makes the call cacheable.",
            "command": r"""curl --silent --show-error --get "https://countries.trevorblades.com/graphql" --data-urlencode 'query={ languages { code name } }'""",
            "retrieves": "The list of languages known to the graph.",
        },
        {
            "tool": "curl",
            "title": "Introspect the schema",
            "intent": "Ask the graph to describe itself so you can discover every type and field.",
            "command": r"""curl --silent --show-error --request POST "https://countries.trevorblades.com/graphql" --header "Content-Type: application/json" --data '{"query":"{ __schema { queryType { name } types { name kind description } } }"}' --output schema.json""",
            "retrieves": "schema.json with the full type map of the endpoint.",
        },
        {
            "tool": "curl",
            "title": "Authenticated graph call",
            "intent": "Query the GitHub graph with a personal access token from the environment.",
            "command": r"""curl --silent --show-error --request POST "https://api.github.com/graphql" --header "Authorization: Bearer $GITHUB_TOKEN" --header "Content-Type: application/json" --header "User-Agent: APIsGuide/1.0" --data '{"query":"{ viewer { login name repositories(first: 3, orderBy: {field: UPDATED_AT, direction: DESC}) { nodes { name stargazerCount } } } }"}'""",
            "retrieves": "The viewer login plus the three most recently updated repositories.",
        },
        {
            "tool": "curl",
            "title": "Mutation",
            "intent": "Write data through a mutation and read the returned payload.",
            "command": r"""curl --silent --show-error --request POST "https://api.github.com/graphql" --header "Authorization: Bearer $GITHUB_TOKEN" --header "Content-Type: application/json" --data '{"query":"mutation AddStar($id: ID!) { addStar(input: {starrableId: $id}) { starrable { stargazerCount } } }","variables":{"id":"MDEwOlJlcG9zaXRvcnkxMjE0NjQ4Ng=="}}'""",
            "retrieves": "The new stargazer count returned by the mutation payload.",
        },
        {
            "tool": "curl",
            "title": "Inspect timing and errors",
            "intent": "Print the headers and the total time so you can spot a slow resolver.",
            "command": r"""curl --silent --show-error --include --write-out "\ntotal:%{time_total}s\n" --request POST "https://countries.trevorblades.com/graphql" --header "Content-Type: application/json" --data '{"query":"{ country(code: 123) { name } }"}'""",
            "retrieves": "A 400 status with a validation error entry, plus the elapsed time.",
        },
        {
            "tool": "wget",
            "title": "Query with variables",
            "intent": "Post a JSON document with wget and print the response body.",
            "command": r"""wget --quiet --method=POST --header="Content-Type: application/json" --body-data='{"query":"query Country($code: ID!) { country(code: $code) { name capital currency } }","variables":{"code":"JO"}}' --output-document=- "https://countries.trevorblades.com/graphql" """,
            "retrieves": "The same shaped JSON object returned to standard output.",
        },
        {
            "tool": "wget",
            "title": "Query from a file",
            "intent": "Send a saved document without escaping it on the command line.",
            "command": r"""cat > query.json <<'JSON'
{"query":"{ continent(code: \"EU\") { name countries { code name } } }"}
JSON
wget --quiet --method=POST --header="Content-Type: application/json" --body-file=query.json --output-document=europe.json "https://countries.trevorblades.com/graphql" """,
            "retrieves": "europe.json holding every European country in the graph.",
        },
        {
            "tool": "wget",
            "title": "Authenticated graph call",
            "intent": "Attach a bearer token and keep the error body when validation fails.",
            "command": r"""wget --content-on-error --quiet --method=POST --header="Authorization: Bearer $GITHUB_TOKEN" --header="Content-Type: application/json" --header="User-Agent: APIsGuide/1.0" --body-data='{"query":"{ viewer { login } }"}' --output-document=- "https://api.github.com/graphql" """,
            "retrieves": "The viewer login, or the errors array when the token lacks a scope.",
        },
        {
            "tool": "wget",
            "title": "Introspection saved to disk",
            "intent": "Store the schema so a code generator can read it offline.",
            "command": r"""wget --quiet --method=POST --header="Content-Type: application/json" --body-data='{"query":"{ __schema { types { name kind } } }"}' --output-document=schema.json "https://countries.trevorblades.com/graphql" """,
            "retrieves": "schema.json with every type name and kind.",
        },
        {
            "tool": "wget",
            "title": "Trace the exchange",
            "intent": "Show the request and response headers of a graph call for debugging.",
            "command": r"""wget --debug --server-response --method=POST --header="Content-Type: application/json" --body-data='{"query":"{ languages { code } }"}' --output-document=- "https://countries.trevorblades.com/graphql" """,
            "retrieves": "The full header trace plus the language list.",
        },
    ],
    "diagram": "graphql",
}

WEBHOOKS: Dict[str, Any] = {
    "slug": "webhooks",
    "name": "Webhooks",
    "category": "event_driven",
    "tagline": "The provider calls your URL the moment something happens.",
    "description": (
        "A webhook inverts the direction of a normal API call. Instead of polling a provider until something "
        "changes, you register a public HTTPS URL once and the provider sends an HTTP POST to that URL every "
        "time an event fires. The body is a JSON event object, the headers carry a signature and a delivery "
        "identifier, and your endpoint answers with 2xx as fast as it can. Anything slow belongs in a queue, "
        "because most providers treat a slow or failing response as a failed delivery and retry it with a "
        "growing delay."
    ),
    "used_for": [
        "Payment confirmations from a billing provider",
        "Repository events such as a push or a pull request",
        "Delivery and read receipts from messaging platforms",
        "Long running jobs that finish minutes or hours later",
        "Keeping a local cache in step with a system you do not own",
    ],
    "strengths": [
        "No polling, so events arrive within a second of happening",
        "Cheap for both sides because nothing is transferred while nothing happens",
        "Plain HTTP, so any web framework can receive one",
    ],
    "tradeoffs": [
        "Your receiver must be reachable from the public internet",
        "Delivery is at least once, so handlers must be idempotent",
        "Order is not guaranteed, use the event timestamp instead",
        "You own the signature check, a missing check makes the endpoint forgeable",
    ],
    "live_endpoints": [
        {"name": "webhook.site inbox", "url": "https://webhook.site", "auth": "unique URL acts as the secret"},
        {"name": "httpbin echo", "url": "https://httpbin.org/post", "auth": "none"},
        {"name": "GitHub hooks API", "url": "https://api.github.com/repos/OWNER/REPO/hooks", "auth": "bearer token required"},
    ],
    "http": {
        "transport": "Provider to consumer HTTP POST over TLS, one request per event",
        "methods": ["POST", "GET for the verification handshake used by some providers"],
        "request_headers": [
            "Content-Type: application/json",
            "User Agent: provider name",
            "X Hub Signature 256: sha256=HEX",
            "X GitHub Event: push",
            "X Delivery Id: UUID",
            "X Timestamp: unix seconds",
        ],
        "response_headers": ["Your receiver only needs a status code, a body is optional"],
        "status_codes": [
            {"code": "200", "meaning": "Accepted, the provider marks the delivery as done"},
            {"code": "202", "meaning": "Queued for later work, the preferred answer for slow handlers"},
            {"code": "400", "meaning": "The payload could not be parsed"},
            {"code": "401", "meaning": "Signature missing"},
            {"code": "403", "meaning": "Signature present but wrong, treat as an attack"},
            {"code": "410", "meaning": "Tell the provider to stop sending, the hook is retired"},
            {"code": "500", "meaning": "Your handler failed, the provider will retry"},
        ],
        "sample_request": (
            "POST /hooks/billing HTTP/1.1\n"
            "Host: api.yourapp.com\n"
            "Content-Type: application/json\n"
            "X GitHub Event: push\n"
            "X Hub Signature 256: sha256=9f86d081884c7d659a2feaa0c55ad015\n"
            "X Delivery Id: 8f1c2b3a\n\n"
            "{\n"
            "  \"event\": \"push\",\n"
            "  \"repository\": \"guide/api\",\n"
            "  \"pusher\": \"maya\",\n"
            "  \"occurred_at\": \"2026-08-27T09:41:00Z\"\n"
            "}"
        ),
        "sample_response": "HTTP/1.1 202 Accepted\nContent-Length: 0",
    },
    "auth": {
        "summary": (
            "Here you are the server, so authentication runs in reverse. You must prove the caller really is the "
            "provider before you trust a single field. The proof is a shared secret used to sign the raw body, "
            "compared in constant time, together with a timestamp that blocks replays."
        ),
        "schemes": [
            {"name": "HMAC signature", "header": "X Hub Signature 256: sha256=HEX", "note": "Sign the exact raw bytes, never the parsed object"},
            {"name": "Timestamped signature", "header": "Stripe Signature: t=UNIX,v1=HEX", "note": "Reject anything older than five minutes"},
            {"name": "Bearer token", "header": "Authorization: Bearer TOKEN", "note": "Simple but leaks if the URL is logged upstream"},
            {"name": "Mutual TLS", "header": "client certificate", "note": "Strongest option when the provider supports it"},
            {"name": "Secret in the path", "header": "https://api.yourapp.com/hooks/RANDOM", "note": "Weak on its own, useful as a second layer"},
        ],
        "oauth_flows": [
            {
                "name": "Authorization code",
                "when": "Registering the hook on behalf of a user account",
                "steps": "The user grants your app a scope such as write:repo_hook, and your app uses that access token to create the subscription through the provider API.",
            },
            {
                "name": "Client credentials",
                "when": "Your platform registers hooks for its own tenant",
                "steps": "A machine token with a hooks scope creates, lists and deletes subscriptions.",
            },
            {
                "name": "Outbound token minting",
                "when": "You are the provider sending the hook",
                "steps": "Mint a short lived signed token per delivery so the receiver can verify the sender without a shared static secret.",
            },
        ],
        "authorization": [
            "One secret per subscription, never one global secret",
            "Bind the event to the tenant that owns the subscription before writing anything",
            "Drop events for objects the subscription is not allowed to see",
            "Store the delivery id and ignore a repeat, which makes the handler idempotent",
        ],
        "hardening": [
            "Compare signatures with a constant time function",
            "Verify the timestamp window to stop replays",
            "Read the raw body before any parser touches it",
            "Answer quickly and push the work onto a queue",
            "Allow list the provider egress ranges when they are published",
        ],
    },
    "commands": [
        {
            "tool": "curl",
            "title": "Send a test delivery to an inbox you own",
            "intent": "Open webhook.site, copy your unique URL, then post a realistic event to it.",
            "command": r"""curl --silent --show-error --request POST "https://webhook.site/YOUR_UNIQUE_ID" --header "Content-Type: application/json" --header "X-Event-Name: order_created" --data '{"event":"order_created","id":"evt_1042","amount":2599,"currency":"JOD"}'""",
            "retrieves": "The inbox page shows the body, the headers and the source address of the delivery.",
        },
        {
            "tool": "curl",
            "title": "Echo a delivery and read it back",
            "intent": "Use httpbin as a receiver that returns everything it was sent.",
            "command": r"""curl --silent --show-error --request POST "https://httpbin.org/post" --header "Content-Type: application/json" --header "X-Delivery-Id: 8f1c2b3a" --data '{"event":"push","repository":"guide/api","pusher":"maya"}'""",
            "retrieves": "A JSON object echoing your headers, your JSON body and the origin address.",
        },
        {
            "tool": "curl",
            "title": "Sign the payload the way a provider does",
            "intent": "Compute an HMAC over the raw body and send it in the signature header.",
            "command": r"""SECRET="whsec_test_secret"
PAYLOAD='{"event":"invoice_paid","id":"evt_2087","amount":4999}'
SIGNATURE=$(printf '%s' "$PAYLOAD" | openssl dgst -sha256 -hmac "$SECRET" | awk '{print $2}')
curl --silent --show-error --request POST "https://httpbin.org/post" --header "Content-Type: application/json" --header "X-Hub-Signature-256: sha256=$SIGNATURE" --header "X-Timestamp: $(date +%s)" --data "$PAYLOAD" """,
            "retrieves": "The echo confirms the exact signature header your receiver will verify.",
        },
        {
            "tool": "curl",
            "title": "Register a webhook subscription",
            "intent": "Create a real hook on a repository you own through the GitHub REST API.",
            "command": r"""curl --silent --show-error --request POST "https://api.github.com/repos/OWNER/REPO/hooks" --header "Authorization: Bearer $GITHUB_TOKEN" --header "Accept: application/vnd.github+json" --header "User-Agent: APIsGuide/1.0" --data '{"name":"web","active":true,"events":["push","pull_request"],"config":{"url":"https://webhook.site/YOUR_UNIQUE_ID","content_type":"json","secret":"whsec_test_secret","insecure_ssl":"0"}}'""",
            "retrieves": "The created hook object with its id, its events and its configuration.",
        },
        {
            "tool": "curl",
            "title": "List subscriptions and recent deliveries",
            "intent": "Check which hooks exist and whether the last deliveries succeeded.",
            "command": r"""curl --silent --show-error "https://api.github.com/repos/OWNER/REPO/hooks" --header "Authorization: Bearer $GITHUB_TOKEN" --header "User-Agent: APIsGuide/1.0"
curl --silent --show-error "https://api.github.com/repos/OWNER/REPO/hooks/HOOK_ID/deliveries" --header "Authorization: Bearer $GITHUB_TOKEN" --header "User-Agent: APIsGuide/1.0" """,
            "retrieves": "The hook list, then the delivery log with status codes and durations.",
        },
        {
            "tool": "curl",
            "title": "Ask the provider to resend a ping",
            "intent": "Trigger a delivery on demand instead of waiting for a real event.",
            "command": r"""curl --silent --show-error --request POST "https://api.github.com/repos/OWNER/REPO/hooks/HOOK_ID/pings" --header "Authorization: Bearer $GITHUB_TOKEN" --header "User-Agent: APIsGuide/1.0" --write-out "%{http_code}\n" --output /dev/null""",
            "retrieves": "204 and a ping event landing in your inbox within seconds.",
        },
        {
            "tool": "curl",
            "title": "Retry like a provider",
            "intent": "Reproduce the retry behaviour a provider applies when your receiver fails.",
            "command": r"""curl --silent --show-error --retry 5 --retry-delay 2 --retry-max-time 60 --retry-all-errors --request POST "https://httpbin.org/status/500" --header "Content-Type: application/json" --data '{"event":"retry_demo"}'""",
            "retrieves": "Five attempts with a growing gap, exactly what your endpoint must tolerate.",
        },
        {
            "tool": "curl",
            "title": "Delete a subscription",
            "intent": "Retire a hook when the receiver is gone.",
            "command": r"""curl --silent --show-error --request DELETE "https://api.github.com/repos/OWNER/REPO/hooks/HOOK_ID" --header "Authorization: Bearer $GITHUB_TOKEN" --header "User-Agent: APIsGuide/1.0" --write-out "%{http_code}\n" --output /dev/null""",
            "retrieves": "204, meaning the provider will send nothing further.",
        },
        {
            "tool": "wget",
            "title": "Send a test delivery",
            "intent": "Post an event body to your inbox URL with wget.",
            "command": r"""wget --quiet --method=POST --header="Content-Type: application/json" --header="X-Event-Name: order_created" --body-data='{"event":"order_created","id":"evt_1042","amount":2599}' --output-document=- "https://webhook.site/YOUR_UNIQUE_ID" """,
            "retrieves": "The inbox records the delivery and wget prints the acknowledgement.",
        },
        {
            "tool": "wget",
            "title": "Send a signed delivery",
            "intent": "Attach the HMAC header so you can test signature verification end to end.",
            "command": r"""SECRET="whsec_test_secret"
PAYLOAD='{"event":"invoice_paid","id":"evt_2087"}'
SIGNATURE=$(printf '%s' "$PAYLOAD" | openssl dgst -sha256 -hmac "$SECRET" | awk '{print $2}')
wget --quiet --method=POST --header="Content-Type: application/json" --header="X-Hub-Signature-256: sha256=$SIGNATURE" --body-data="$PAYLOAD" --output-document=- "https://httpbin.org/post" """,
            "retrieves": "The echo shows the signature header your handler must recompute.",
        },
        {
            "tool": "wget",
            "title": "Register a subscription",
            "intent": "Create the hook through the provider API using a token.",
            "command": r"""wget --quiet --method=POST --header="Authorization: Bearer $GITHUB_TOKEN" --header="Accept: application/vnd.github+json" --header="Content-Type: application/json" --header="User-Agent: APIsGuide/1.0" --body-data='{"name":"web","active":true,"events":["push"],"config":{"url":"https://webhook.site/YOUR_UNIQUE_ID","content_type":"json","secret":"whsec_test_secret"}}' --output-document=hook.json "https://api.github.com/repos/OWNER/REPO/hooks" """,
            "retrieves": "hook.json with the identifier you need for pings and deletion.",
        },
        {
            "tool": "wget",
            "title": "Read the delivery log",
            "intent": "Pull the recent deliveries so you can inspect failures.",
            "command": r"""wget --quiet --header="Authorization: Bearer $GITHUB_TOKEN" --header="User-Agent: APIsGuide/1.0" --output-document=deliveries.json "https://api.github.com/repos/OWNER/REPO/hooks/HOOK_ID/deliveries" """,
            "retrieves": "deliveries.json with the status, duration and redelivery flag of each attempt.",
        },
        {
            "tool": "wget",
            "title": "Retry a failing receiver",
            "intent": "Model provider retries and keep the error body for inspection.",
            "command": r"""wget --content-on-error --tries=5 --waitretry=4 --method=POST --header="Content-Type: application/json" --body-data='{"event":"retry_demo"}' --output-document=- "https://httpbin.org/status/500" """,
            "retrieves": "Each attempt logged, with the failing body preserved.",
        },
    ],
    "diagram": "webhooks",
}

WEBSOCKETS: Dict[str, Any] = {
    "slug": "websockets",
    "name": "WebSockets",
    "category": "event_driven",
    "tagline": "One handshake, then a permanent two way channel with no request needed.",
    "description": (
        "A WebSocket starts life as an ordinary HTTP request that asks to change protocol. If the server agrees "
        "it answers 101 and the same TCP connection stops speaking HTTP and starts carrying frames. From that "
        "moment either side may send at any time, with no polling and no new handshake, and the overhead per "
        "message drops to a few bytes. That makes it the right tool when both directions matter and when the "
        "gap between an event and the screen must be measured in milliseconds."
    ),
    "used_for": [
        "Chat and presence indicators",
        "Trading prices, dashboards and live scores",
        "Collaborative editing where every keystroke is broadcast",
        "Multiplayer game state",
        "GraphQL subscriptions and live query results",
    ],
    "strengths": [
        "True bidirectional flow with no polling",
        "Very low overhead per message once the channel is open",
        "Runs over port 443 so it passes through most networks",
    ],
    "tradeoffs": [
        "The connection is stateful, which complicates load balancing and deployment",
        "Reconnect, resume and backoff logic is your responsibility",
        "Proxies may kill idle connections, so you need heartbeats",
        "Command line tooling is thin, wget cannot speak it at all",
    ],
    "live_endpoints": [
        {"name": "Echo service", "url": "wss://echo.websocket.events", "auth": "none"},
        {"name": "Postman echo", "url": "wss://ws.postman-echo.com/raw", "auth": "none"},
        {"name": "Binance market stream", "url": "wss://stream.binance.com:9443/ws/btcusdt@trade", "auth": "none for public streams"},
    ],
    "http": {
        "transport": "HTTP 1.1 upgrade to a framed full duplex channel, or HTTP 2 with extended connect",
        "methods": ["GET for the handshake, then frames rather than methods"],
        "request_headers": [
            "Connection: Upgrade",
            "Upgrade: websocket",
            "Sec WebSocket Version: 13",
            "Sec WebSocket Key: base64 nonce",
            "Sec WebSocket Protocol: graphql transport ws",
            "Origin: https://app.example.com",
        ],
        "response_headers": [
            "HTTP/1.1 101 Switching Protocols",
            "Upgrade: websocket",
            "Connection: Upgrade",
            "Sec WebSocket Accept: hashed nonce",
        ],
        "status_codes": [
            {"code": "101", "meaning": "Handshake accepted, frames may now flow"},
            {"code": "400", "meaning": "Malformed upgrade request"},
            {"code": "401", "meaning": "Credential missing at the handshake"},
            {"code": "403", "meaning": "Origin rejected or scope insufficient"},
            {"code": "426", "meaning": "Upgrade required, the client sent a plain request"},
            {"code": "1000", "meaning": "Frame close code, normal shutdown"},
            {"code": "1006", "meaning": "Frame close code, connection lost without a close frame"},
            {"code": "1011", "meaning": "Frame close code, the server hit an unexpected error"},
        ],
        "sample_request": (
            "GET / HTTP/1.1\n"
            "Host: echo.websocket.events\n"
            "Upgrade: websocket\n"
            "Connection: Upgrade\n"
            "Sec WebSocket Key: dGhlIHNhbXBsZSBub25jZQ==\n"
            "Sec WebSocket Version: 13"
        ),
        "sample_response": (
            "HTTP/1.1 101 Switching Protocols\n"
            "Upgrade: websocket\n"
            "Connection: Upgrade\n"
            "Sec WebSocket Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=\n\n"
            "frame text: echo.websocket.events sponsored by Lob.com\n"
            "frame text: hello from APIs Guide"
        ),
    },
    "auth": {
        "summary": (
            "Everything is decided at the handshake, because after 101 there are no headers left to send. A "
            "browser cannot set an Authorization header on a WebSocket, so real deployments either rely on a "
            "cookie, put a short lived ticket in the query string, or send the credential as the first frame "
            "and close the socket if it does not arrive in time."
        ),
        "schemes": [
            {"name": "Cookie at the handshake", "header": "Cookie: session=VALUE", "note": "Works in browsers, needs an origin check"},
            {"name": "Bearer at the handshake", "header": "Authorization: Bearer TOKEN", "note": "Available to native and command line clients"},
            {"name": "Single use ticket", "header": "wss://host/stream?ticket=SHORT_LIVED", "note": "Minted over HTTPS, valid for seconds, one use only"},
            {"name": "First frame credential", "header": "connection_init payload", "note": "The pattern used by GraphQL subscriptions"},
            {"name": "Subprotocol carrier", "header": "Sec WebSocket Protocol: bearer, TOKEN", "note": "A workaround for browser header limits"},
        ],
        "oauth_flows": [
            {
                "name": "Authorization code with PKCE, then a ticket",
                "when": "A browser app opens a stream for a signed in user",
                "steps": "The app signs in over HTTPS, calls a ticket endpoint with the access token, and opens the socket with that one use ticket in the query string.",
            },
            {
                "name": "Client credentials",
                "when": "A backend consumer subscribes to a stream",
                "steps": "The service obtains a machine token and sends it in the Authorization header of the upgrade request.",
            },
            {
                "name": "Token refresh over the open channel",
                "when": "The session outlives the token",
                "steps": "The server sends a warning frame before expiry and the client pushes a new token in a control frame instead of reconnecting.",
            },
        ],
        "authorization": [
            "Check the origin header on every handshake, it is the CSRF defence for sockets",
            "Authorize each subscribe message, not only the connection",
            "Bind the socket to a tenant and filter every broadcast by that binding",
            "Close with 1008 when a client asks for a channel it may not read",
            "Rate limit inbound frames per socket and cap the frame size",
        ],
        "hardening": [
            "Always use wss so the upgrade cannot be read or rewritten",
            "Never leave a long lived token in a query string, use a one time ticket",
            "Send ping frames and drop sockets that stop answering",
            "Reconnect with exponential backoff plus jitter to avoid a thundering herd",
        ],
    },
    "commands": [
        {
            "tool": "curl",
            "title": "Perform the upgrade handshake by hand",
            "intent": "Send the raw upgrade headers and read the 101 answer with the accept value.",
            "command": r"""curl --include --no-buffer --http1.1 --max-time 10 \
  --header "Connection: Upgrade" \
  --header "Upgrade: websocket" \
  --header "Sec-WebSocket-Version: 13" \
  --header "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \
  --header "Origin: https://echo.websocket.events" \
  "https://echo.websocket.events" """,
            "retrieves": "HTTP/1.1 101 Switching Protocols followed by the first frames the server pushes.",
        },
        {
            "tool": "curl",
            "title": "Open a real socket with the ws scheme",
            "intent": "Use the WebSocket support built into curl 7.86 and later.",
            "command": r"""curl --version | head -n 2
curl --no-buffer --max-time 15 "wss://echo.websocket.events" """,
            "retrieves": "The greeting frame from the echo service, printed as it arrives.",
        },
        {
            "tool": "curl",
            "title": "Send a message and read the echo",
            "intent": "Push one text frame into the channel and print what comes back.",
            "command": r"""printf 'hello from APIs Guide' | curl --no-buffer --max-time 15 --data-binary @- "wss://echo.websocket.events" """,
            "retrieves": "The same text returned as a frame by the echo server.",
        },
        {
            "tool": "curl",
            "title": "Subscribe to a public market stream",
            "intent": "Read a continuous public feed until the time budget ends.",
            "command": r"""curl --no-buffer --max-time 20 "wss://stream.binance.com:9443/ws/btcusdt@trade" """,
            "retrieves": "A stream of JSON trade frames with price, quantity and timestamp.",
        },
        {
            "tool": "curl",
            "title": "Authenticated handshake",
            "intent": "Attach a bearer token or a ticket to the upgrade request.",
            "command": r"""curl --include --no-buffer --http1.1 --max-time 10 \
  --header "Authorization: Bearer $STREAM_TOKEN" \
  --header "Connection: Upgrade" \
  --header "Upgrade: websocket" \
  --header "Sec-WebSocket-Version: 13" \
  --header "Sec-WebSocket-Key: $(head -c 16 /dev/urandom | base64)" \
  --header "Sec-WebSocket-Protocol: graphql-transport-ws" \
  "https://api.example.com/stream" """,
            "retrieves": "101 when the token is accepted, or 401 and 403 when it is not.",
        },
        {
            "tool": "curl",
            "title": "Mint a ticket then open the socket",
            "intent": "Trade a long lived token for a short lived ticket before connecting.",
            "command": r"""TICKET=$(curl --silent --request POST "https://api.example.com/stream/tickets" --header "Authorization: Bearer $ACCESS_TOKEN" | python -c "import sys,json;print(json.load(sys.stdin)['ticket'])")
curl --no-buffer --max-time 20 "wss://api.example.com/stream?ticket=$TICKET" """,
            "retrieves": "A ticket first, then the live frames of the authorized stream.",
        },
        {
            "tool": "curl",
            "title": "Trace the upgrade for debugging",
            "intent": "Print every byte of the handshake including the TLS negotiation.",
            "command": r"""curl --verbose --trace-time --no-buffer --max-time 10 --http1.1 \
  --header "Connection: Upgrade" \
  --header "Upgrade: websocket" \
  --header "Sec-WebSocket-Version: 13" \
  --header "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \
  "https://ws.postman-echo.com/raw" """,
            "retrieves": "A timestamped trace showing the request, the 101 answer and the first frames.",
        },
        {
            "tool": "wget",
            "title": "Confirm that wget cannot upgrade",
            "intent": "See what a WebSocket endpoint answers when a plain HTTP client asks for it.",
            "command": r"""wget --server-response --content-on-error --tries=1 --timeout=10 --output-document=- "https://echo.websocket.events" """,
            "retrieves": "A 200 or 426 page, never a 101, because wget speaks HTTP only and stops there.",
        },
        {
            "tool": "wget",
            "title": "Send the upgrade headers and read the refusal",
            "intent": "Prove that adding the headers is not enough, the client must also frame the traffic.",
            "command": r"""wget --server-response --content-on-error --tries=1 \
  --header="Connection: Upgrade" \
  --header="Upgrade: websocket" \
  --header="Sec-WebSocket-Version: 13" \
  --header="Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \
  --output-document=- "https://ws.postman-echo.com/raw" """,
            "retrieves": "The status line and headers, after which wget gives up on the switch.",
        },
        {
            "tool": "wget",
            "title": "Fetch the ticket that a socket client will use",
            "intent": "Use wget for the HTTPS half of the flow and hand the ticket to a socket client.",
            "command": r"""wget --quiet --method=POST --header="Authorization: Bearer $ACCESS_TOKEN" --header="Content-Type: application/json" --body-data='{"channel":"prices"}' --output-document=ticket.json "https://api.example.com/stream/tickets" """,
            "retrieves": "ticket.json with a short lived credential for the upgrade request.",
        },
        {
            "tool": "wget",
            "title": "Poll a fallback endpoint",
            "intent": "When no socket client is available, fall back to a polled snapshot of the same data.",
            "command": r"""wget --quiet --output-document=- "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT" """,
            "retrieves": "One price snapshot, the polling answer to what the stream delivers continuously.",
        },
    ],
    "diagram": "websockets",
}

STYLES: List[Dict[str, Any]] = [REST, GRAPHQL, WEBHOOKS, WEBSOCKETS]


PLAYGROUND_NOTES: Dict[str, Dict[str, Any]] = {
    "rest": {
        "base": "http://127.0.0.1:8000/api/v1/demo",
        "summary": "The backend keeps a small set of posts and authors in memory and answers real HTTP calls against them.",
        "state": [
            "Records live in memory, so a restart brings the seed data back.",
            "The terminal stores an access token as TOKEN once you run the grant.",
        ],
    },
    "graphql": {
        "base": "http://127.0.0.1:8000/api/v1/demo/graphql",
        "summary": "A small schema with posts, authors, a viewer and two mutations, resolved by hand inside the service layer.",
        "state": [
            "Queries and mutations read the same store the REST routes use.",
            "Errors arrive inside an errors array while the transport still answers 200.",
        ],
    },
    "webhooks": {
        "base": "http://127.0.0.1:8000/api/v1/demo/webhooks",
        "summary": "Create an inbox, register a subscription, fire an event and read the signed delivery back.",
        "state": [
            "An inbox named demo and a subscription named sub_demo always exist.",
            "The terminal stores your inbox as INBOX and your subscription as SUBSCRIPTION.",
        ],
    },
    "websockets": {
        "base": "ws://127.0.0.1:8000/api/v1/demo/ws",
        "summary": "A ticker socket pushes a generated price frame roughly every second and answers anything you send it.",
        "state": [
            "A ticket lasts sixty seconds and can be spent once.",
            "The terminal stores it as TICKET and closes the socket when you press stop.",
        ],
    },
}

for entry in STYLES:
    entry["local_commands"] = LOCAL_COMMANDS[entry["slug"]]
    entry["playground"] = PLAYGROUND_NOTES[entry["slug"]]
