const API_PREFIX = "/api/v1/";
const LOCAL_HOSTS = ["127.0.0.1", "localhost", "0.0.0.0"];

const CURL_VALUE_FLAGS = new Set([
  "--request",
  "-X",
  "--header",
  "-H",
  "--data",
  "-d",
  "--data-raw",
  "--data-binary",
  "--data-ascii",
  "--data-urlencode",
  "--json",
  "--user",
  "-u",
  "--oauth2-bearer",
  "--url",
  "--max-time",
  "-m",
  "--connect-timeout",
  "--retry",
  "--retry-delay",
  "--retry-max-time",
  "--write-out",
  "-w",
  "--output",
  "-o",
  "--dump-header",
  "-D",
  "--user-agent",
  "-A",
  "--form",
  "-F",
  "--cookie",
  "-b",
  "--cookie-jar",
  "-c",
  "--limit-rate",
]);

const WGET_VALUE_FLAGS = new Set(["--output-document", "-O", "--directory-prefix", "-P"]);

export class RunnerError extends Error {}

export function substitute(source, variables) {
  return source.replace(/\$\{?([A-Z_]{2,20})\}?/g, (match, name) => {
    if (Object.prototype.hasOwnProperty.call(variables, name)) {
      return variables[name];
    }
    return match;
  });
}

export function tokenize(source) {
  const text = source.replace(/\\[ \t]*\r?\n/g, " ").replace(/\\(?=\s|$)/g, " ");
  const tokens = [];
  let current = "";
  let quote = null;
  let touched = false;

  for (let index = 0; index < text.length; index += 1) {
    const char = text[index];
    if (quote) {
      if (char === "\\" && quote === '"' && index + 1 < text.length) {
        index += 1;
        current += text[index];
        continue;
      }
      if (char === quote) {
        quote = null;
        continue;
      }
      current += char;
      continue;
    }
    if (char === '"' || char === "'") {
      quote = char;
      touched = true;
      continue;
    }
    if (/\s/.test(char)) {
      if (current || touched) {
        if (touched || current !== "\\") {
          tokens.push(current);
        }
        current = "";
        touched = false;
      }
      continue;
    }
    current += char;
  }
  if (quote) {
    throw new RunnerError("A quote was opened and never closed.");
  }
  if ((current || touched) && (touched || current !== "\\")) {
    tokens.push(current);
  }
  return tokens;
}

function splitHeader(raw) {
  const at = raw.indexOf(":");
  if (at < 0) {
    throw new RunnerError("A header needs the shape Name: Value.");
  }
  return [raw.slice(0, at).trim(), raw.slice(at + 1).trim()];
}

function basic(pair) {
  return "Basic " + window.btoa(pair);
}

function parseCurl(tokens) {
  const spec = {
    tool: "curl",
    method: null,
    url: null,
    headers: {},
    body: null,
    query: [],
    getMode: false,
    notes: [],
  };
  let dataFields = [];

  for (let index = 1; index < tokens.length; index += 1) {
    const token = tokens[index];
    const equals = token.startsWith("--") && token.includes("=") ? token.indexOf("=") : -1;
    const flag = equals > 0 ? token.slice(0, equals) : token;
    const inline = equals > 0 ? token.slice(equals + 1) : null;
    const needsValue = CURL_VALUE_FLAGS.has(flag);
    const value = needsValue ? (inline !== null ? inline : tokens[(index += 1)]) : null;

    if (needsValue && value === undefined) {
      throw new RunnerError("The flag " + flag + " needs a value.");
    }

    switch (flag) {
      case "--request":
      case "-X":
        spec.method = value.toUpperCase();
        break;
      case "--header":
      case "-H": {
        const [name, headerValue] = splitHeader(value);
        spec.headers[name] = headerValue;
        break;
      }
      case "--data":
      case "-d":
      case "--data-raw":
      case "--data-binary":
      case "--data-ascii":
        spec.body = spec.body === null ? value : spec.body + "&" + value;
        break;
      case "--json":
        spec.body = value;
        spec.headers["Content-Type"] = "application/json";
        spec.headers.Accept = "application/json";
        break;
      case "--data-urlencode":
        dataFields.push(value);
        break;
      case "--get":
      case "-G":
        spec.getMode = true;
        break;
      case "--url":
        spec.url = value;
        break;
      case "--user":
      case "-u":
        spec.headers.Authorization = basic(value);
        break;
      case "--oauth2-bearer":
        spec.headers.Authorization = "Bearer " + value;
        break;
      case "--user-agent":
      case "-A":
        spec.notes.push("The browser controls the user agent, so " + flag + " is ignored here.");
        break;
      case "--head":
      case "-I":
        spec.method = "HEAD";
        break;
      case "--silent":
      case "-s":
      case "--show-error":
      case "-S":
      case "--include":
      case "-i":
      case "--no-buffer":
      case "-N":
      case "--compressed":
      case "--location":
      case "-L":
      case "--fail":
      case "-f":
      case "--fail-with-body":
      case "--http1.1":
      case "--http2":
      case "--globoff":
      case "-g":
        break;
      case "--max-time":
      case "-m":
      case "--connect-timeout":
      case "--retry":
      case "--retry-delay":
      case "--retry-max-time":
      case "--retry-all-errors":
      case "--retry-connrefused":
      case "--write-out":
      case "-w":
      case "--output":
      case "-o":
      case "--dump-header":
      case "-D":
      case "--cookie":
      case "-b":
      case "--cookie-jar":
      case "-c":
      case "--limit-rate":
      case "--form":
      case "-F":
        spec.notes.push("The flag " + flag + " belongs to the shell, so the browser terminal skips it.");
        break;
      default:
        if (token.startsWith("-")) {
          spec.notes.push("Unknown flag " + token + " was skipped.");
        } else if (!spec.url) {
          spec.url = token;
        }
    }
  }

  if (dataFields.length > 0) {
    if (spec.getMode) {
      spec.query = dataFields;
    } else {
      spec.body = dataFields.join("&");
    }
  }
  if (spec.getMode) {
    spec.method = "GET";
  }
  if (!spec.method) {
    spec.method = spec.body === null ? "GET" : "POST";
  }
  return spec;
}

function parseWget(tokens) {
  const spec = {
    tool: "wget",
    method: null,
    url: null,
    headers: {},
    body: null,
    query: [],
    getMode: false,
    notes: [],
  };
  let user = null;
  let password = null;

  for (let index = 1; index < tokens.length; index += 1) {
    const token = tokens[index];
    const equals = token.indexOf("=");
    const flag = token.startsWith("--") && equals > 0 ? token.slice(0, equals) : token;
    const inline = token.startsWith("--") && equals > 0 ? token.slice(equals + 1) : null;
    const needsValue = WGET_VALUE_FLAGS.has(flag) && inline === null;
    const value = inline !== null ? inline : needsValue ? tokens[(index += 1)] : null;

    switch (flag) {
      case "--method":
        spec.method = String(value).toUpperCase();
        break;
      case "--header":
        {
          const [name, headerValue] = splitHeader(String(value));
          spec.headers[name] = headerValue;
        }
        break;
      case "--body-data":
      case "--post-data":
        spec.body = String(value);
        break;
      case "--body-file":
      case "--post-file":
        throw new RunnerError("The browser terminal has no file system, so " + flag + " cannot run here.");
      case "--user":
      case "--http-user":
        user = String(value);
        break;
      case "--password":
      case "--http-password":
        password = String(value);
        break;
      case "--output-document":
      case "-O":
        spec.notes.push("Output goes to this pane instead of a file.");
        break;
      case "--quiet":
      case "-q":
      case "--no-verbose":
      case "-nv":
      case "--server-response":
      case "-S":
      case "--content-on-error":
      case "--debug":
      case "-d":
      case "--auth-no-challenge":
      case "--show-progress":
      case "--compression":
      case "--https-only":
        break;
      default:
        if (token.startsWith("-")) {
          spec.notes.push("The flag " + flag + " is a transfer option that the browser handles for you.");
        } else if (!spec.url) {
          spec.url = token;
        }
    }
  }

  if (user !== null) {
    spec.headers.Authorization = basic(user + ":" + (password || ""));
  }
  if (!spec.method) {
    spec.method = spec.body === null ? "GET" : "POST";
  }
  return spec;
}

export function parse(command) {
  const tokens = tokenize(command.trim());
  if (tokens.length === 0) {
    throw new RunnerError("Type a curl or a wget command.");
  }
  if (/^(printf|echo|export|cat|python|openssl|awk|grep|bash|sh|node)$/i.test(tokens[0])) {
    throw new RunnerError(
      "The terminal runs curl and wget only. Shell helpers such as " + tokens[0] + " belong in your own shell."
    );
  }
  if (tokens[0] === "curl") {
    return finish(parseCurl(tokens));
  }
  if (tokens[0] === "wget") {
    return finish(parseWget(tokens));
  }
  throw new RunnerError("Start the line with curl or with wget.");
}

function finish(spec) {
  if (!spec.url) {
    throw new RunnerError("That command carries no address.");
  }
  const target = normalize(spec.url);
  spec.kind = target.kind;
  spec.target = target.href;
  if (target.rewritten) {
    spec.notes.push("The address was pointed at this page so the call stays on one origin.");
  }
  if (spec.query.length > 0) {
    const separator = spec.target.includes("?") ? "&" : "?";
    spec.target += separator + spec.query.map(encodeField).join("&");
    spec.query = [];
  }
  if (
    (spec.headers.Upgrade || spec.headers.upgrade || "").toLowerCase() === "websocket" &&
    spec.kind === "http"
  ) {
    spec.kind = "websocket";
    spec.target = spec.target.replace(/^http/, "ws");
    spec.notes.push("The upgrade headers were recognised, so the terminal opened a real socket.");
  }
  return spec;
}

function encodeField(field) {
  const at = field.indexOf("=");
  if (at < 0) {
    return encodeURIComponent(field);
  }
  return encodeURIComponent(field.slice(0, at)) + "=" + encodeURIComponent(field.slice(at + 1));
}

function normalize(raw) {
  let parsed;
  try {
    parsed = new URL(raw, window.location.origin);
  } catch (error) {
    throw new RunnerError("That address could not be read.");
  }

  const scheme = parsed.protocol.replace(":", "");
  if (!["http", "https", "ws", "wss"].includes(scheme)) {
    throw new RunnerError("Only http and ws addresses run here.");
  }
  if (!LOCAL_HOSTS.includes(parsed.hostname) && parsed.host !== window.location.host) {
    throw new RunnerError(
      "The browser terminal only calls this app. Copy the command into your own shell to reach " +
        parsed.hostname +
        "."
    );
  }
  if (!parsed.pathname.startsWith(API_PREFIX)) {
    throw new RunnerError("The path has to start with " + API_PREFIX + " on this app.");
  }

  const socket = scheme === "ws" || scheme === "wss";
  const base = socket
    ? (window.location.protocol === "https:" ? "wss://" : "ws://") + window.location.host
    : window.location.origin;
  const href = base + parsed.pathname + parsed.search;
  return {
    kind: socket ? "websocket" : "http",
    href,
    rewritten: parsed.host !== window.location.host,
  };
}

export function pretty(text) {
  try {
    return JSON.stringify(JSON.parse(text), null, 2);
  } catch (error) {
    return text;
  }
}

export function harvest(text) {
  const found = {};
  try {
    const payload = JSON.parse(text);
    const source = payload && payload.delivery ? { ...payload, ...payload.delivery } : payload;
    if (source && typeof source === "object") {
      if (typeof source.access_token === "string") {
        found.TOKEN = source.access_token;
      }
      if (typeof source.inbox_id === "string") {
        found.INBOX = source.inbox_id;
      }
      if (typeof source.subscription_id === "string") {
        found.SUBSCRIPTION = source.subscription_id;
      }
      if (typeof source.ticket === "string") {
        found.TICKET = source.ticket;
      }
    }
  } catch (error) {
    return found;
  }
  return found;
}
