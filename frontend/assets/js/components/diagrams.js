const HEAD = 'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 340" class="diagram" role="img"';

function marker(id, color) {
  return (
    '<marker id="' + id + '" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">' +
    '<path d="M 0 0 L 10 5 L 0 10 z" fill="' + color + '"/></marker>'
  );
}

const REST = `<svg ${HEAD} aria-label="A client sends one HTTP request and the server answers with one representation">
<defs>
${marker("rest_out", "var(--accent)")}
${marker("rest_in", "var(--signal)")}
</defs>
<rect x="18" y="96" width="170" height="120" rx="14" fill="var(--ink_700)" stroke="var(--accent)"/>
<text x="103" y="140" text-anchor="middle" fill="var(--diagram_text)" font-size="15">Client</text>
<text x="103" y="164" text-anchor="middle" fill="var(--diagram_text)" font-size="11">curl or wget</text>
<text x="103" y="184" text-anchor="middle" fill="var(--diagram_text)" font-size="11">holds no session</text>
<rect x="532" y="96" width="170" height="120" rx="14" fill="var(--ink_700)" stroke="var(--signal)"/>
<text x="617" y="140" text-anchor="middle" fill="var(--diagram_text)" font-size="15">Server</text>
<text x="617" y="164" text-anchor="middle" fill="var(--diagram_text)" font-size="11">resource at a URL</text>
<text x="617" y="184" text-anchor="middle" fill="var(--diagram_text)" font-size="11">stateless handler</text>
<rect x="286" y="26" width="148" height="52" rx="10" fill="var(--ink_800)" stroke="var(--line_hard)"/>
<text x="360" y="48" text-anchor="middle" fill="var(--diagram_text)" font-size="11">edge cache</text>
<text x="360" y="66" text-anchor="middle" fill="var(--diagram_text)" font-size="10">ETag, max age</text>
<line x1="192" y1="132" x2="524" y2="132" stroke="var(--accent)" stroke-width="2" marker-end="url(#rest_out)"/>
<text x="358" y="122" text-anchor="middle" fill="var(--diagram_text)" font-size="12">GET /posts?userId=1</text>
<line x1="524" y1="186" x2="192" y2="186" stroke="var(--signal)" stroke-width="2" marker-end="url(#rest_in)"/>
<text x="358" y="206" text-anchor="middle" fill="var(--diagram_text)" font-size="12">200 OK, application/json</text>
<line x1="270" y1="126" x2="330" y2="80" stroke="var(--line_hard)" stroke-width="1.5" stroke-dasharray="4 4"/>
<line x1="450" y1="80" x2="500" y2="126" stroke="var(--line_hard)" stroke-width="1.5" stroke-dasharray="4 4"/>
<text x="360" y="262" text-anchor="middle" fill="var(--diagram_text)" font-size="11">One request, one answer, then the connection is free</text>
<text x="360" y="286" text-anchor="middle" fill="var(--diagram_text)" font-size="11">Authorization travels with every single call</text>
</svg>`;

const GRAPHQL = `<svg ${HEAD} aria-label="A single endpoint resolves one query across several data sources">
<defs>
${marker("gql_out", "var(--accent)")}
${marker("gql_in", "var(--signal)")}
${marker("gql_side", "var(--text_low)")}
</defs>
<rect x="18" y="120" width="160" height="106" rx="14" fill="var(--ink_700)" stroke="var(--accent)"/>
<text x="98" y="158" text-anchor="middle" fill="var(--diagram_text)" font-size="15">Client</text>
<text x="98" y="180" text-anchor="middle" fill="var(--diagram_text)" font-size="11">picks the fields</text>
<text x="98" y="198" text-anchor="middle" fill="var(--diagram_text)" font-size="11">it needs</text>
<rect x="286" y="104" width="150" height="138" rx="14" fill="var(--ink_700)" stroke="var(--signal)"/>
<text x="361" y="140" text-anchor="middle" fill="var(--diagram_text)" font-size="15">/graphql</text>
<text x="361" y="164" text-anchor="middle" fill="var(--diagram_text)" font-size="11">typed schema</text>
<text x="361" y="184" text-anchor="middle" fill="var(--diagram_text)" font-size="11">resolver per field</text>
<text x="361" y="204" text-anchor="middle" fill="var(--diagram_text)" font-size="11">depth and cost limits</text>
<rect x="546" y="34" width="156" height="58" rx="12" fill="var(--ink_800)" stroke="var(--line_hard)"/>
<text x="624" y="60" text-anchor="middle" fill="var(--diagram_text)" font-size="12">users table</text>
<text x="624" y="78" text-anchor="middle" fill="var(--diagram_text)" font-size="10">SQL</text>
<rect x="546" y="142" width="156" height="58" rx="12" fill="var(--ink_800)" stroke="var(--line_hard)"/>
<text x="624" y="168" text-anchor="middle" fill="var(--diagram_text)" font-size="12">orders service</text>
<text x="624" y="186" text-anchor="middle" fill="var(--diagram_text)" font-size="10">internal REST</text>
<rect x="546" y="250" width="156" height="58" rx="12" fill="var(--ink_800)" stroke="var(--line_hard)"/>
<text x="624" y="276" text-anchor="middle" fill="var(--diagram_text)" font-size="12">search index</text>
<text x="624" y="294" text-anchor="middle" fill="var(--diagram_text)" font-size="10">cache</text>
<line x1="182" y1="150" x2="278" y2="150" stroke="var(--accent)" stroke-width="2" marker-end="url(#gql_out)"/>
<text x="230" y="138" text-anchor="middle" fill="var(--diagram_text)" font-size="11">query</text>
<line x1="278" y1="198" x2="182" y2="198" stroke="var(--signal)" stroke-width="2" marker-end="url(#gql_in)"/>
<text x="230" y="218" text-anchor="middle" fill="var(--diagram_text)" font-size="11">data</text>
<line x1="440" y1="140" x2="540" y2="70" stroke="var(--text_low)" stroke-width="1.5" marker-end="url(#gql_side)"/>
<line x1="440" y1="172" x2="540" y2="172" stroke="var(--text_low)" stroke-width="1.5" marker-end="url(#gql_side)"/>
<line x1="440" y1="206" x2="540" y2="276" stroke="var(--text_low)" stroke-width="1.5" marker-end="url(#gql_side)"/>
<text x="361" y="288" text-anchor="middle" fill="var(--diagram_text)" font-size="11">One round trip, one JSON object shaped like the query</text>
<text x="361" y="310" text-anchor="middle" fill="var(--diagram_text)" font-size="11">Field level checks decide what each token may read</text>
</svg>`;

const WEBHOOKS = `<svg ${HEAD} aria-label="A provider posts an event to a registered consumer URL and the consumer verifies the signature">
<defs>
${marker("hook_reg", "var(--text_low)")}
${marker("hook_push", "var(--rose)")}
${marker("hook_ack", "var(--signal)")}
</defs>
<rect x="18" y="112" width="176" height="118" rx="14" fill="var(--ink_700)" stroke="var(--rose)"/>
<text x="106" y="150" text-anchor="middle" fill="var(--diagram_text)" font-size="15">Provider</text>
<text x="106" y="174" text-anchor="middle" fill="var(--diagram_text)" font-size="11">event happens</text>
<text x="106" y="194" text-anchor="middle" fill="var(--diagram_text)" font-size="11">signs the raw body</text>
<text x="106" y="214" text-anchor="middle" fill="var(--diagram_text)" font-size="11">retries on failure</text>
<rect x="524" y="112" width="178" height="118" rx="14" fill="var(--ink_700)" stroke="var(--signal)"/>
<text x="613" y="150" text-anchor="middle" fill="var(--diagram_text)" font-size="15">Your receiver</text>
<text x="613" y="174" text-anchor="middle" fill="var(--diagram_text)" font-size="11">public HTTPS URL</text>
<text x="613" y="194" text-anchor="middle" fill="var(--diagram_text)" font-size="11">verifies HMAC</text>
<text x="613" y="214" text-anchor="middle" fill="var(--diagram_text)" font-size="11">queues the work</text>
<rect x="286" y="24" width="148" height="56" rx="12" fill="var(--ink_800)" stroke="var(--line_hard)"/>
<text x="360" y="48" text-anchor="middle" fill="var(--diagram_text)" font-size="12">subscription</text>
<text x="360" y="66" text-anchor="middle" fill="var(--diagram_text)" font-size="10">url, events, secret</text>
<line x1="524" y1="120" x2="440" y2="66" stroke="var(--text_low)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#hook_reg)"/>
<text x="500" y="86" text-anchor="middle" fill="var(--diagram_text)" font-size="10">register once</text>
<line x1="284" y1="66" x2="198" y2="120" stroke="var(--text_low)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#hook_reg)"/>
<line x1="200" y1="150" x2="516" y2="150" stroke="var(--rose)" stroke-width="2" marker-end="url(#hook_push)"/>
<text x="358" y="140" text-anchor="middle" fill="var(--diagram_text)" font-size="12">POST /hooks with X Hub Signature 256</text>
<line x1="516" y1="200" x2="200" y2="200" stroke="var(--signal)" stroke-width="2" marker-end="url(#hook_ack)"/>
<text x="358" y="220" text-anchor="middle" fill="var(--diagram_text)" font-size="12">202 Accepted, fast and empty</text>
<text x="360" y="272" text-anchor="middle" fill="var(--diagram_text)" font-size="11">Delivery is at least once, so every handler must be idempotent</text>
<text x="360" y="296" text-anchor="middle" fill="var(--diagram_text)" font-size="11">A slow answer counts as a failure and triggers a retry</text>
</svg>`;

const WEBSOCKETS = `<svg ${HEAD} aria-label="An HTTP upgrade becomes a permanent two way frame channel">
<defs>
${marker("ws_up", "var(--accent)")}
${marker("ws_down", "var(--signal)")}
${marker("ws_frame", "var(--amber)")}
</defs>
<rect x="18" y="96" width="164" height="150" rx="14" fill="var(--ink_700)" stroke="var(--accent)"/>
<text x="100" y="134" text-anchor="middle" fill="var(--diagram_text)" font-size="15">Client</text>
<text x="100" y="158" text-anchor="middle" fill="var(--diagram_text)" font-size="11">sends the upgrade</text>
<text x="100" y="178" text-anchor="middle" fill="var(--diagram_text)" font-size="11">reconnects with</text>
<text x="100" y="196" text-anchor="middle" fill="var(--diagram_text)" font-size="11">backoff and jitter</text>
<text x="100" y="220" text-anchor="middle" fill="var(--diagram_text)" font-size="11">answers ping frames</text>
<rect x="538" y="96" width="164" height="150" rx="14" fill="var(--ink_700)" stroke="var(--signal)"/>
<text x="620" y="134" text-anchor="middle" fill="var(--diagram_text)" font-size="15">Server</text>
<text x="620" y="158" text-anchor="middle" fill="var(--diagram_text)" font-size="11">answers 101</text>
<text x="620" y="178" text-anchor="middle" fill="var(--diagram_text)" font-size="11">holds the socket</text>
<text x="620" y="196" text-anchor="middle" fill="var(--diagram_text)" font-size="11">pushes when ready</text>
<text x="620" y="220" text-anchor="middle" fill="var(--diagram_text)" font-size="11">closes with a code</text>
<line x1="186" y1="120" x2="530" y2="120" stroke="var(--accent)" stroke-width="2" marker-end="url(#ws_up)"/>
<text x="358" y="110" text-anchor="middle" fill="var(--diagram_text)" font-size="12">GET with Upgrade: websocket</text>
<line x1="530" y1="156" x2="186" y2="156" stroke="var(--signal)" stroke-width="2" marker-end="url(#ws_down)"/>
<text x="358" y="176" text-anchor="middle" fill="var(--diagram_text)" font-size="12">101 Switching Protocols</text>
<rect x="196" y="196" width="326" height="74" rx="12" fill="var(--ink_800)" stroke="var(--amber)" stroke-dasharray="6 5"/>
<text x="359" y="220" text-anchor="middle" fill="var(--diagram_text)" font-size="12">one open channel</text>
<line x1="220" y1="240" x2="498" y2="240" stroke="var(--amber)" stroke-width="1.8" marker-end="url(#ws_frame)"/>
<line x1="498" y1="258" x2="220" y2="258" stroke="var(--amber)" stroke-width="1.8" marker-end="url(#ws_frame)"/>
<text x="360" y="300" text-anchor="middle" fill="var(--diagram_text)" font-size="11">After the handshake there are no headers left, so credentials arrive first</text>
<text x="360" y="322" text-anchor="middle" fill="var(--diagram_text)" font-size="11">wget stops at the handshake, curl carries frames from release 7.86</text>
</svg>`;

const DIAGRAMS = {
  rest: REST,
  graphql: GRAPHQL,
  webhooks: WEBHOOKS,
  websockets: WEBSOCKETS,
};

export function diagramMarkup(key) {
  return DIAGRAMS[key] || null;
}
