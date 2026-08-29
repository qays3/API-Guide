import { el, mount } from "../dom.js";
import { RunnerError, harvest, parse, pretty, substitute } from "../services/runner.js";

const MAX_LINES = 400;
const FRAME_LIMIT = 40;
const SOCKET_LIFETIME = 60000;

export function createTerminal(title) {
  const variables = {};
  const history = [];
  let historyIndex = 0;
  let socket = null;
  let socketTimer = null;
  let busy = false;

  const log = el("div", { className: "console_log", attrs: { role: "log", "aria-live": "polite" } });
  const chips = el("div", { className: "console_vars" });
  const input = el("input", {
    className: "console_input",
    attrs: {
      type: "text",
      spellcheck: "false",
      autocomplete: "off",
      "aria-label": "Command line",
      placeholder: "curl --silent http://127.0.0.1:8000/api/v1/demo/posts",
    },
  });

  const stopButton = el("button", {
    className: "copy_button",
    text: "Stop",
    attrs: { type: "button", disabled: "disabled" },
  });
  const clearButton = el("button", { className: "copy_button", text: "Clear", attrs: { type: "button" } });
  const runButton = el("button", { className: "console_run", text: "Run", attrs: { type: "button" } });

  function write(text, tone) {
    const line = el("div", { className: "console_line" + (tone ? " tone_" + tone : ""), text });
    log.appendChild(line);
    while (log.childElementCount > MAX_LINES) {
      log.removeChild(log.firstChild);
    }
    log.scrollTop = log.scrollHeight;
  }

  function writeBlock(text, tone) {
    String(text)
      .split("\n")
      .forEach((piece) => write(piece, tone));
  }

  function refreshChips() {
    const names = Object.keys(variables);
    mount(
      chips,
      names.length === 0
        ? el("span", { className: "console_hint", text: "No stored values yet. Run a token, inbox or ticket call." })
        : names.map((name) =>
            el("span", { className: "badge tone_client", text: name + " " + short(variables[name]) })
          )
    );
  }

  function short(value) {
    return value.length > 14 ? value.slice(0, 11) + "..." : value;
  }

  function closeSocket(reason) {
    if (socketTimer) {
      window.clearTimeout(socketTimer);
      socketTimer = null;
    }
    if (socket) {
      const open = socket;
      socket = null;
      try {
        open.close(1000, "closed by the terminal");
      } catch (error) {
        write("The socket was already gone.", "warn");
      }
      write(reason || "Socket closed.", "warn");
    }
    stopButton.setAttribute("disabled", "disabled");
    input.placeholder = "curl --silent http://127.0.0.1:8000/api/v1/demo/posts";
  }

  async function runHttp(spec) {
    const started = performance.now();
    const options = {
      method: spec.method,
      headers: spec.headers,
      credentials: "omit",
      cache: "no-store",
      redirect: "follow",
      referrerPolicy: "no-referrer",
    };
    if (spec.body !== null && !["GET", "HEAD"].includes(spec.method)) {
      options.body = spec.body;
      if (!Object.keys(spec.headers).some((name) => name.toLowerCase() === "content-type")) {
        options.headers["Content-Type"] = "application/x-www-form-urlencoded";
      }
    }

    const response = await fetch(spec.target, options);
    const elapsed = Math.round(performance.now() - started);
    const text = await response.text();

    write("HTTP " + response.status + " " + response.statusText + "  " + elapsed + " ms", response.ok ? "ok" : "error");
    ["content-type", "content-length", "cache-control", "retry-after"].forEach((name) => {
      const value = response.headers.get(name);
      if (value) {
        write(name + ": " + value, "dim");
      }
    });
    if (text) {
      writeBlock(pretty(text), "body");
    } else {
      write("The body was empty.", "dim");
    }

    const found = harvest(text);
    Object.entries(found).forEach(([name, value]) => {
      variables[name] = value;
      write("stored " + name, "ok");
    });
    if (Object.keys(found).length > 0) {
      refreshChips();
    }
  }

  function runSocket(spec) {
    return new Promise((resolve) => {
      let frames = 0;
      let connection;
      try {
        connection = new WebSocket(spec.target);
      } catch (error) {
        write("The socket could not be opened.", "error");
        resolve();
        return;
      }
      socket = connection;
      stopButton.removeAttribute("disabled");
      input.placeholder = "type a frame and press enter, or stop";
      write("Opening " + spec.target, "dim");

      socketTimer = window.setTimeout(() => closeSocket("Socket closed after the time budget."), SOCKET_LIFETIME);

      connection.addEventListener("open", () => {
        write("Socket open. Frames follow.", "ok");
        if (spec.body) {
          connection.send(spec.body);
          write("sent " + spec.body, "sent");
        }
        resolve();
      });
      connection.addEventListener("message", (event) => {
        frames += 1;
        writeBlock(pretty(String(event.data)), "frame");
        if (frames >= FRAME_LIMIT) {
          closeSocket("Frame limit reached, socket closed.");
        }
      });
      connection.addEventListener("error", () => {
        write("The socket reported an error.", "error");
      });
      connection.addEventListener("close", (event) => {
        if (socket === connection) {
          socket = null;
          stopButton.setAttribute("disabled", "disabled");
          write("Socket closed with code " + event.code + ".", "warn");
        }
        resolve();
      });
    });
  }

  async function run(command) {
    const source = String(command || "").trim();
    if (!source || busy) {
      return;
    }
    if (/^(stop|close|exit)$/i.test(source)) {
      closeSocket("Socket closed on request.");
      return;
    }
    if (/^clear$/i.test(source)) {
      mount(log, []);
      return;
    }
    if (socket && !/^(curl|wget)\b/.test(source)) {
      socket.send(source);
      write("sent " + source, "sent");
      return;
    }

    busy = true;
    runButton.setAttribute("disabled", "disabled");
    history.push(source);
    historyIndex = history.length;
    write("$ " + source, "prompt");

    try {
      const resolved = substitute(source, variables);
      if (resolved !== source) {
        write("resolved to " + resolved.replace(/\s+/g, " ").slice(0, 160), "dim");
      }
      const spec = parse(resolved);
      spec.notes.forEach((note) => write(note, "dim"));
      if (spec.kind === "websocket") {
        closeSocket();
        await runSocket(spec);
      } else {
        await runHttp(spec);
      }
    } catch (error) {
      if (error instanceof RunnerError) {
        write(error.message, "error");
      } else {
        write("The request failed. Is the backend still running?", "error");
      }
    } finally {
      busy = false;
      runButton.removeAttribute("disabled");
      write("", "dim");
    }
  }

  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      const value = input.value;
      input.value = "";
      run(value);
      return;
    }
    if (event.key === "ArrowUp" && history.length > 0) {
      event.preventDefault();
      historyIndex = Math.max(0, historyIndex - 1);
      input.value = history[historyIndex] || "";
    }
    if (event.key === "ArrowDown" && history.length > 0) {
      event.preventDefault();
      historyIndex = Math.min(history.length, historyIndex + 1);
      input.value = history[historyIndex] || "";
    }
  });

  runButton.addEventListener("click", () => {
    const value = input.value;
    input.value = "";
    run(value);
  });
  stopButton.addEventListener("click", () => closeSocket("Socket closed on request."));
  clearButton.addEventListener("click", () => mount(log, []));

  const element = el("div", { className: "console" }, [
    el("div", { className: "console_bar" }, [
      el("span", { className: "terminal_dot" }),
      el("span", { className: "terminal_dot" }),
      el("span", { className: "terminal_dot" }),
      el("span", { className: "console_title", text: title || "terminal" }),
      el("div", { className: "console_actions" }, [stopButton, clearButton]),
    ]),
    chips,
    log,
    el("div", { className: "console_prompt" }, [
      el("span", { className: "console_caret", text: "$" }),
      input,
      runButton,
    ]),
  ]);

  refreshChips();

  return { element, run, focus: () => input.focus() };
}