<p align="center">
  <img src="frontend/assets/img/logo.png" alt="APIs Guide" width="140" />
</p>

<h1 align="center">APIs Guide</h1>

APIs Guide is a study project about the four common ways an API moves data between a client and a server:
REST, GraphQL, Webhooks and WebSockets. It exists to make the differences concrete. Instead of reading a
description and imagining the traffic, you read the description, look at the drawing, then run a real curl
or wget command and watch the answer arrive.

Developed by [Qays Sarayra](https://qayssarayra.com/).

## Why it exists

Most explanations of API styles stop at the vocabulary. This project goes one step further and gives every
style a working endpoint on your own machine, so learning happens by doing:

* You see the request shape, the status codes and the credential model side by side for all four styles.
* You run the same idea in curl and in wget, which teaches the flags at the same time as the concept.
* You watch a webhook get signed, delivered and verified, rather than reading about HMAC in the abstract.
* You open a WebSocket, receive frames, send one back and close it, all from the page.
* Nothing is mocked in the browser. The backend answers every call with data it generated for you.

It is built for anyone learning API design, students preparing for interviews, backend developers who want
a reference they can run, and anyone who has copied a curl command without knowing what half the flags do.

## What the guide covers

**REST** treats data as resources at addresses and moves them with HTTP verbs. Every call carries its own
context, which is why caching, proxies and retries work so well with it.

**GraphQL** replaces a wide surface of routes with one endpoint and a typed schema. The client names the
fields it wants and the server returns exactly that shape, which removes the over fetching problem at the
cost of losing cache by URL.

**Webhooks** invert the direction. You register a public address once and the provider sends an HTTP POST
the moment an event happens. Your job is to verify the signature, answer fast and stay idempotent, because
delivery is at least once and order is not guaranteed.

**WebSockets** turn a normal HTTP request into a permanent two way channel. After the upgrade there are no
more headers, so credentials have to arrive at the handshake or in the first frame.

Each style gets its description, its use cases and costs, its transport details, the headers and status
codes you will meet, its authentication schemes and OAuth flows, its authorization and hardening rules, a
diagram, and two sets of commands: one against public endpoints on the internet, one against this app.

The curl and wget page is a focused flag reference. It carries only the options that come up while building
an API, split by client, and every option has an example you can run to see its effect.

## Running it

```bash
cd backend
python -m venv myenv
.\myenv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:8000/`. The backend serves the interface, so both sides share one origin and there
is no build step. Settings come from environment variables prefixed with `APIS_GUIDE_`, for example
`APIS_GUIDE_PORT=9000`.

## The endpoints

Everything lives under `/api/v1`. The first group serves the written guide. The rest is the playground,
under `/api/v1/demo`, where the data is generated and kept in memory until you restart the server.

### Guide content

| Method | Path | What it returns |
| --- | --- | --- |
| GET | `/health` | Liveness and version |
| GET | `/catalog` | The categories and the four style summaries |
| GET | `/styles/{slug}` | One style in full with all of its commands |
| GET | `/styles/{slug}/commands?tool=curl` | The commands for one client only |
| GET | `/tools` | The curl and wget flag reference |
| GET | `/search?term=oauth` | A search across the styles and the commands |

### REST playground

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/demo/posts` | A collection, filtered by `limit`, `author` and `published` |
| GET | `/demo/posts/{id}` | A single record |
| POST | `/demo/posts` | Creates a record and answers 201 |
| PATCH, PUT | `/demo/posts/{id}` | Updates a record |
| DELETE | `/demo/posts/{id}` | Removes a record and answers 204 |
| GET | `/demo/authors` | The authors with how many posts each owns |
| POST | `/demo/oauth/token` | The client credentials grant, returns a bearer token |
| GET | `/demo/me` | The identity behind a token |
| GET | `/demo/posts/private/all` | Drafts, guarded by the `posts.read` scope |
| GET | `/demo/basic-auth` | Basic authentication, to compare with bearer |
| GET | `/demo/status/{code}` | Answers with whatever status you ask for |
| POST | `/demo/echo` | Returns the method, headers and body it received |

Demo credentials: client `guide` with secret `guide_secret` for the token grant, and user `guide` with
password `s3cret` for basic authentication.

### GraphQL playground

| Method | Path | What it does |
| --- | --- | --- |
| POST | `/demo/graphql` | Runs queries, mutations and introspection |
| GET | `/demo/graphql?query=...` | The same document sent over GET |

The schema exposes `posts`, `post`, `authors`, `viewer` and `__schema`, with `createPost`, `publishPost`
and `deletePost` as mutations. Ask for a field that does not exist and you get the lesson that matters:
status 200, a null value and an errors array.

### Webhooks playground

| Method | Path | What it does |
| --- | --- | --- |
| POST | `/demo/webhooks/inboxes` | Creates a receiving address |
| POST | `/demo/webhooks/subscriptions` | Registers events, an inbox and a signing secret |
| GET | `/demo/webhooks/subscriptions` | Lists the subscriptions |
| POST | `/demo/webhooks/events` | Fires an event, signed with HMAC SHA256 and delivered |
| POST | `/demo/webhooks/inboxes/{id}` | Lets you play the provider and deliver a body yourself |
| GET | `/demo/webhooks/inboxes/{id}/deliveries` | Shows what arrived, headers included |
| POST | `/demo/webhooks/verify` | Compares a signature against the expected digest |

An inbox named `demo` and a subscription named `sub_demo` always exist, so you can fire an event before
creating anything.

### WebSockets playground

| Protocol | Path | What it does |
| --- | --- | --- |
| POST | `/demo/ws/tickets` | Issues a one use ticket that lasts sixty seconds |
| WS | `/demo/ws/ticker?symbol=GUIDE` | Pushes a generated price frame about once a second |
| WS | `/demo/ws/echo` | Returns every frame you send it |
| GET | `/demo/ws/ticker` | Answers 426 to show what a plain HTTP client gets |

## The terminal in the page

There is a Terminal entry in the header, and the same panel appears on every style page and on the flag
reference. Press Run on any command, or type your own:

```bash
curl --silent --show-error --get "http://127.0.0.1:8000/api/v1/demo/posts" --data-urlencode "limit=3"
wget --quiet --output-document=- "http://127.0.0.1:8000/api/v1/demo/posts?limit=2"
curl --no-buffer "ws://127.0.0.1:8000/api/v1/demo/ws/ticker?symbol=GUIDE"
```

The terminal reads the flags and issues the request itself. Nothing reaches a shell, and only addresses
under `/api/v1` on this origin will run, so the page can never act as a proxy to the wider internet. A `ws`
address opens a real socket: type a frame to send it, press Stop to close it, and it closes on its own
after a frame limit and a time budget. Values that come back, such as a token, an inbox identifier, a
subscription and a ticket, are stored and substituted into later commands so multi step flows work in
order.

## A note on safety

The playground is a learning environment, not a public service. It holds everything in memory, ships a
strict content security policy, sets protective response headers, validates every path and query parameter,
caps body sizes and rate limits the API. Keep it on `127.0.0.1` while you study, and leave debug mode off
anywhere else.