from typing import Any, Dict, List

BASE = "http://127.0.0.1:8000/api/v1/demo"

CURL: Dict[str, Any] = {
    "key": "curl",
    "name": "curl",
    "summary": (
        "curl transfers data with URLs and prints it to the terminal. It gives you direct control over the "
        "method, the headers, the body and the credential, which is why it is the client people reach for "
        "while building an API."
    ),
    "version_hint": "curl --version prints the release, the TLS backend and the protocol list",
    "strengths": [
        "Direct control over every part of the request",
        "Prints the answer straight to the screen",
        "Speaks WebSockets from release 7.86",
        "Write out variables turn a call into a measurement",
    ],
    "limits": [
        "Retries are opt in rather than automatic",
        "No recursive site mirroring",
    ],
    "features": [
        {
            "group": "The calls you make all day",
            "flags": [
                {
                    "flag": "--silent --show-error",
                    "purpose": "Drop the progress meter but keep real errors visible. Almost every scripted call wants this pair.",
                    "example": 'curl --silent --show-error "' + BASE + '/posts?limit=2"',
                    "retrieves": "Two posts and nothing else on the screen.",
                    "runnable": True,
                },
                {
                    "flag": "--request METHOD, -X",
                    "purpose": "Choose the method when it is not the GET or POST that curl would pick for you.",
                    "example": 'curl --silent --request DELETE "' + BASE + '/posts/4"',
                    "retrieves": "Status 204 the first time, 404 after the record is gone.",
                    "runnable": True,
                },
                {
                    "flag": "--header NAME: VALUE, -H",
                    "purpose": "Add any request header. Repeat it as many times as you need.",
                    "example": (
                        'curl --silent "' + BASE + '/posts/1" \\\n'
                        '  --header "Accept: application/json" \\\n'
                        '  --header "X-Request-Id: guide-001"'
                    ),
                    "retrieves": "One post, requested with two extra headers.",
                    "runnable": True,
                },
                {
                    "flag": "--data, -d",
                    "purpose": "Send a body. It implies POST, so pair it with a content type when you send JSON.",
                    "example": (
                        'curl --silent --request POST "' + BASE + '/posts" \\\n'
                        '  --header "Content-Type: application/json" \\\n'
                        '  --data \'{"title":"From the flag guide","author":"maya"}\''
                    ),
                    "retrieves": "Status 201 and the record the server stored.",
                    "runnable": True,
                },
                {
                    "flag": "--get -G with --data-urlencode",
                    "purpose": "Build a query string safely instead of escaping values by hand.",
                    "example": (
                        'curl --silent --get "' + BASE + '/posts" \\\n'
                        '  --data-urlencode "limit=2" \\\n'
                        '  --data-urlencode "author=maya"'
                    ),
                    "retrieves": "Only the posts written by maya, encoded correctly.",
                    "runnable": True,
                },
                {
                    "flag": "--data @file",
                    "purpose": "Read the body from a file when the payload is long, such as a GraphQL document.",
                    "example": (
                        'curl --silent --request POST "' + BASE + '/graphql" \\\n'
                        '  --header "Content-Type: application/json" \\\n'
                        '  --data \'{"query":"{ posts(limit: 1) { id title } }"}\''
                    ),
                    "retrieves": "The same shape you would get from a saved document.",
                    "runnable": True,
                },
            ],
        },
        {
            "group": "Credentials",
            "flags": [
                {
                    "flag": "--header Authorization: Bearer",
                    "purpose": "The normal way to carry a token. Keep the value in an environment variable.",
                    "example": (
                        'curl --silent "' + BASE + '/me" \\\n'
                        '  --header "Authorization: Bearer $TOKEN"'
                    ),
                    "retrieves": "The identity behind the token. Run the token call first.",
                    "runnable": True,
                },
                {
                    "flag": "--oauth2-bearer TOKEN",
                    "purpose": "Same result with less typing, curl builds the header for you.",
                    "example": 'curl --silent --oauth2-bearer "$TOKEN" "' + BASE + '/posts/private/all"',
                    "retrieves": "The unpublished drafts, guarded by the posts.read scope.",
                    "runnable": True,
                },
                {
                    "flag": "--user USER:PASSWORD, -u",
                    "purpose": "Basic authentication without encoding the pair yourself.",
                    "example": 'curl --silent --user "guide:s3cret" "' + BASE + '/basic-auth"',
                    "retrieves": "A confirmation object, or 401 when the pair is wrong.",
                    "runnable": True,
                },
                {
                    "flag": "--netrc",
                    "purpose": "Read the credential from a protected file so it never lands in your shell history.",
                    "example": 'curl --silent --netrc "' + BASE + '/me"',
                    "retrieves": "The same identity call, with the secret kept outside the command.",
                    "runnable": False,
                },
            ],
        },
        {
            "group": "Reading the answer",
            "flags": [
                {
                    "flag": "--include, -i",
                    "purpose": "Print the status line and the response headers above the body.",
                    "example": 'curl --silent --include "' + BASE + '/status/503"',
                    "retrieves": "The 503 status with its headers and the small JSON body.",
                    "runnable": True,
                },
                {
                    "flag": "--dump-header FILE, -D",
                    "purpose": "Keep the headers separately while the body goes somewhere else.",
                    "example": 'curl --silent --dump-header headers.txt --output body.json "' + BASE + '/posts"',
                    "retrieves": "Two files in a shell. In this terminal the body prints instead.",
                    "runnable": True,
                },
                {
                    "flag": "--fail, -f",
                    "purpose": "Exit with an error code on 4xx and 5xx, which is what a script wants.",
                    "example": 'curl --silent --fail "' + BASE + '/status/404"',
                    "retrieves": "No body and a failing exit code in a real shell.",
                    "runnable": True,
                },
                {
                    "flag": "--write-out, -w",
                    "purpose": "Print variables such as the status code and the total time after the transfer.",
                    "example": (
                        'curl --silent --output /dev/null \\\n'
                        '  --write-out "code:%{http_code} time:%{time_total}s\\n" \\\n'
                        '  "' + BASE + '/posts"'
                    ),
                    "retrieves": "One line with the status and the elapsed time. This pane reports both anyway.",
                    "runnable": True,
                },
                {
                    "flag": "--verbose, -v",
                    "purpose": "Show the whole exchange, request headers included, when something looks wrong.",
                    "example": 'curl --verbose "' + BASE + '/posts/1"',
                    "retrieves": "The full trace in a shell, the parsed answer here.",
                    "runnable": True,
                },
            ],
        },
        {
            "group": "Surviving a bad network",
            "flags": [
                {
                    "flag": "--retry N",
                    "purpose": "Try again on a transient failure. Pair it with a delay and a budget.",
                    "example": (
                        'curl --silent --retry 3 --retry-delay 2 --retry-all-errors \\\n'
                        '  "' + BASE + '/status/503"'
                    ),
                    "retrieves": "The final answer after the retry budget is spent.",
                    "runnable": True,
                },
                {
                    "flag": "--max-time and --connect-timeout",
                    "purpose": "Cap the whole call and the connection phase so a hung server cannot block a job.",
                    "example": 'curl --silent --connect-timeout 5 --max-time 20 "' + BASE + '/posts"',
                    "retrieves": "The collection, or an error if the budget runs out.",
                    "runnable": True,
                },
                {
                    "flag": "--location, -L",
                    "purpose": "Follow redirects, which matters the moment an API moves a path.",
                    "example": 'curl --silent --location "' + BASE + '/posts/2"',
                    "retrieves": "The post, following any redirect on the way.",
                    "runnable": True,
                },
                {
                    "flag": "--compressed",
                    "purpose": "Ask for a compressed body and let curl decode it.",
                    "example": 'curl --silent --compressed "' + BASE + '/posts?limit=10"',
                    "retrieves": "The same JSON over fewer bytes.",
                    "runnable": True,
                },
            ],
        },
        {
            "group": "Streams and sockets",
            "flags": [
                {
                    "flag": "ws and wss addresses",
                    "purpose": "Open a WebSocket straight from curl, available from release 7.86.",
                    "example": 'curl --no-buffer "ws://127.0.0.1:8000/api/v1/demo/ws/ticker?symbol=GUIDE"',
                    "retrieves": "An open frame, then a tick frame about once a second.",
                    "runnable": True,
                },
                {
                    "flag": "--no-buffer, -N",
                    "purpose": "Print streamed data as it arrives instead of waiting for the end.",
                    "example": 'curl --no-buffer --data "ping" "ws://127.0.0.1:8000/api/v1/demo/ws/echo"',
                    "retrieves": "The frame you sent, returned by the echo socket.",
                    "runnable": True,
                },
                {
                    "flag": "Upgrade headers by hand",
                    "purpose": "Send the handshake yourself when you want to read the 101 answer.",
                    "example": (
                        'curl --include --no-buffer --http1.1 \\\n'
                        '  --header "Connection: Upgrade" \\\n'
                        '  --header "Upgrade: websocket" \\\n'
                        '  --header "Sec-WebSocket-Version: 13" \\\n'
                        '  --header "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \\\n'
                        '  "http://127.0.0.1:8000/api/v1/demo/ws/ticker?symbol=SOCK"'
                    ),
                    "retrieves": "The upgrade, then the first frames of the stream.",
                    "runnable": True,
                },
            ],
        },
    ],
}

WGET: Dict[str, Any] = {
    "key": "wget",
    "name": "wget",
    "summary": (
        "wget is a non interactive downloader. It writes to a file by default, retries on its own and keeps "
        "working after you close the shell, which makes it the tool for scheduled jobs and for pulling API "
        "answers to disk."
    ),
    "version_hint": "wget --version prints the release and the compiled features",
    "strengths": [
        "Retries and resumes with no extra effort",
        "Runs unattended in the background",
        "Simple credential flags",
    ],
    "limits": [
        "No WebSocket support, it stops at the handshake",
        "Throws away the error body unless you ask for it",
        "Every flag takes an equals sign, which is easy to forget",
    ],
    "features": [
        {
            "group": "The calls you make all day",
            "flags": [
                {
                    "flag": "--quiet --output-document=-",
                    "purpose": "Print the body to the screen instead of writing a file. This is the pair that turns wget into an API client.",
                    "example": 'wget --quiet --output-document=- "' + BASE + '/posts?limit=2"',
                    "retrieves": "Two posts printed to standard output.",
                    "runnable": True,
                },
                {
                    "flag": "--method=METHOD",
                    "purpose": "Pick the verb. Without it wget sends GET, or POST when a body is present.",
                    "example": (
                        'wget --quiet --method=PATCH \\\n'
                        '  --header="Content-Type: application/json" \\\n'
                        '  --body-data=\'{"published":true}\' \\\n'
                        '  --output-document=- "' + BASE + '/posts/3"'
                    ),
                    "retrieves": "The updated record.",
                    "runnable": True,
                },
                {
                    "flag": "--header=NAME: VALUE",
                    "purpose": "Add a header. Repeat the flag for each one, and keep the equals sign.",
                    "example": (
                        'wget --quiet --header="Accept: application/json" \\\n'
                        '  --header="X-Request-Id: guide-002" \\\n'
                        '  --output-document=- "' + BASE + '/posts/1"'
                    ),
                    "retrieves": "One post requested with two extra headers.",
                    "runnable": True,
                },
                {
                    "flag": "--body-data=STRING",
                    "purpose": "Send an inline body. Use --body-file when the payload lives on disk.",
                    "example": (
                        'wget --quiet --method=POST \\\n'
                        '  --header="Content-Type: application/json" \\\n'
                        '  --body-data=\'{"title":"From wget","author":"omar"}\' \\\n'
                        '  --output-document=- "' + BASE + '/posts"'
                    ),
                    "retrieves": "Status 201 and the created record.",
                    "runnable": True,
                },
                {
                    "flag": "--output-document=FILE, -O",
                    "purpose": "Choose the file name yourself rather than letting the URL decide it.",
                    "example": 'wget --quiet --output-document=posts.json "' + BASE + '/posts"',
                    "retrieves": "posts.json in a shell. In this terminal the body prints instead.",
                    "runnable": True,
                },
            ],
        },
        {
            "group": "Credentials",
            "flags": [
                {
                    "flag": "--header=Authorization: Bearer",
                    "purpose": "Carry a token, the same as curl. wget has no bearer shortcut.",
                    "example": (
                        'wget --quiet --header="Authorization: Bearer $TOKEN" \\\n'
                        '  --output-document=- "' + BASE + '/me"'
                    ),
                    "retrieves": "The identity behind the token. Run the token call first.",
                    "runnable": True,
                },
                {
                    "flag": "--user= --password= --auth-no-challenge",
                    "purpose": "Basic authentication. The third flag sends the credential without waiting for a 401.",
                    "example": (
                        'wget --quiet --user=guide --password=s3cret --auth-no-challenge \\\n'
                        '  --output-document=- "' + BASE + '/basic-auth"'
                    ),
                    "retrieves": "A confirmation object from the playground.",
                    "runnable": True,
                },
                {
                    "flag": "--load-cookies and --save-cookies",
                    "purpose": "Reuse a session across runs when the API uses cookies.",
                    "example": (
                        'wget --quiet --save-cookies=jar.txt --keep-session-cookies \\\n'
                        '  --output-document=- "' + BASE + '/posts"'
                    ),
                    "retrieves": "The collection plus a cookie jar on disk.",
                    "runnable": True,
                },
            ],
        },
        {
            "group": "Reading the answer",
            "flags": [
                {
                    "flag": "--server-response, -S",
                    "purpose": "Print the status line and the response headers.",
                    "example": (
                        'wget --server-response --quiet --output-document=- \\\n'
                        '  "' + BASE + '/posts/1"'
                    ),
                    "retrieves": "The header trace followed by the post.",
                    "runnable": True,
                },
                {
                    "flag": "--content-on-error",
                    "purpose": "Keep the body of a 4xx or 5xx answer. Without it the JSON error is thrown away.",
                    "example": (
                        'wget --content-on-error --quiet --output-document=- \\\n'
                        '  "' + BASE + '/status/422"'
                    ),
                    "retrieves": "The error payload rather than an empty file.",
                    "runnable": True,
                },
                {
                    "flag": "--spider",
                    "purpose": "Check that an address answers without downloading anything.",
                    "example": 'wget --spider --server-response "' + BASE + '/posts"',
                    "retrieves": "The status line only, useful in a health check.",
                    "runnable": True,
                },
                {
                    "flag": "--debug, -d",
                    "purpose": "Full protocol trace when a request behaves in a way you cannot explain.",
                    "example": 'wget --debug --output-document=- "' + BASE + '/posts/2"',
                    "retrieves": "Every header in a shell, the parsed answer here.",
                    "runnable": True,
                },
            ],
        },
        {
            "group": "Surviving a bad network",
            "flags": [
                {
                    "flag": "--tries=N and --waitretry=SECONDS",
                    "purpose": "Control how many attempts wget makes and how long it waits between them.",
                    "example": (
                        'wget --tries=4 --waitretry=3 --content-on-error --quiet \\\n'
                        '  --output-document=- "' + BASE + '/status/503"'
                    ),
                    "retrieves": "The final answer after the attempts are spent.",
                    "runnable": True,
                },
                {
                    "flag": "--timeout=SECONDS",
                    "purpose": "Set every timeout at once, or tune the DNS, connect and read phases one by one.",
                    "example": (
                        'wget --timeout=15 --connect-timeout=5 --quiet \\\n'
                        '  --output-document=- "' + BASE + '/posts"'
                    ),
                    "retrieves": "The collection, or a clean failure inside the budget.",
                    "runnable": True,
                },
                {
                    "flag": "--retry-on-http-error=CODES",
                    "purpose": "Retry on the status codes you choose, not only on transport failures.",
                    "example": (
                        'wget --retry-on-http-error=503,429 --tries=3 --quiet \\\n'
                        '  --content-on-error --output-document=- "' + BASE + '/status/429"'
                    ),
                    "retrieves": "The answer after wget stops retrying.",
                    "runnable": True,
                },
                {
                    "flag": "--compression=auto",
                    "purpose": "Accept a compressed body when the build supports it.",
                    "example": (
                        'wget --compression=auto --quiet --output-document=- \\\n'
                        '  "' + BASE + '/posts?limit=10"'
                    ),
                    "retrieves": "The same JSON over fewer bytes.",
                    "runnable": True,
                },
            ],
        },
        {
            "group": "Where wget stops",
            "flags": [
                {
                    "flag": "No upgrade support",
                    "purpose": "A socket path answers 426 because wget speaks HTTP and never switches protocol.",
                    "example": (
                        'wget --content-on-error --quiet --output-document=- \\\n'
                        '  "' + BASE + '/ws/ticker"'
                    ),
                    "retrieves": "Status 426 with a note explaining what the path needs.",
                    "runnable": True,
                },
                {
                    "flag": "--background, -b",
                    "purpose": "Detach the transfer so it survives the shell, useful for long downloads.",
                    "example": 'wget --background --output-document=posts.json "' + BASE + '/posts"',
                    "retrieves": "A process id in a shell, nothing to run inside a browser.",
                    "runnable": False,
                },
            ],
        },
    ],
}

TOOLS: List[Dict[str, Any]] = [CURL, WGET]
