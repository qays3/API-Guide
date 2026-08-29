import { api } from "../api.js";
import { el, mount, svgFromMarkup } from "../dom.js";
import { codeblock, transcript } from "../components/codeblock.js";
import { createTerminal } from "../components/terminal.js";
import { diagramMarkup } from "../components/diagrams.js";
import { skeletonDetail } from "../components/skeleton.js";

function section(index, title, body) {
  return el("section", { className: "section" }, [
    el("div", { className: "section_head" }, [
      el("span", { className: "section_index", text: index }),
      el("h2", { text: title }),
    ]),
    body,
  ]);
}

function bulletPanel(title, items) {
  return el("div", { className: "panel" }, [
    el("h3", { text: title }),
    el(
      "ul",
      { className: "flowlist" },
      items.map((item) => el("li", { text: item }))
    ),
  ]);
}

function table(headers, rows) {
  return el("table", { className: "datatable" }, [
    el("thead", {}, [el("tr", {}, headers.map((head) => el("th", { text: head })))]),
    el(
      "tbody",
      {},
      rows.map((row) =>
        el(
          "tr",
          {},
          row.map((cell, position) =>
            el("td", { className: position === 0 ? "mono" : "", text: cell })
          )
        )
      )
    ),
  ]);
}

function commandList(commands, filter, onRun) {
  const visible = commands.filter((item) => item.tool === filter);
  if (visible.length === 0) {
    return el("p", { className: "command_note", text: "No command matches that filter." });
  }
  return el(
    "div",
    {},
    visible.map((command) =>
      el("article", { className: "command" }, [
        el("div", { className: "command_meta" }, [
          el("span", { className: "badge tone_" + command.tool, text: command.tool }),
          el("h3", { text: command.title }),
        ]),
        el("p", { className: "command_note", text: command.intent }),
        codeblock(command.tool + " command", command.command, command.tool, {
          onRun: command.runnable && onRun ? onRun : null,
        }),
        el("p", { className: "command_note", text: "Returns: " + command.retrieves }),
      ])
    )
  );
}

function commandBrowser(commands, onRun) {
  const host = el("div", {});
  const filters = ["curl", "wget"];
  let active = "curl";

  const tabs = el(
    "div",
    { className: "tabs", attrs: { role: "tablist" } },
    filters.map((filter) =>
      el("button", {
        className: "tab tone_tab_" + filter + (filter === active ? " is_active" : ""),
        text: filter,
        attrs: { type: "button", role: "tab" },
        dataset: { filter },
      })
    )
  );

  const list = el("div", {}, [commandList(commands, active, onRun)]);

  tabs.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button || !button.dataset.filter) {
      return;
    }
    active = button.dataset.filter;
    Array.from(tabs.children).forEach((child) => {
      child.classList.toggle("is_active", child.dataset.filter === active);
    });
    mount(list, commandList(commands, active, onRun));
  });

  return el("div", {}, [tabs, list, host]);
}

export async function styleView(host, slug) {
  mount(host, skeletonDetail());

  const style = await api.style(slug);
  const terminal = createTerminal(style.slug + " terminal");
  const runHere = (command) => {
    if (typeof terminal.element.scrollIntoView === "function") {
      terminal.element.scrollIntoView({ block: "nearest" });
    }
    terminal.run(command);
  };
  const figure = el("div", { className: "panel" });
  const markup = diagramMarkup(style.diagram);
  if (markup) {
    figure.appendChild(svgFromMarkup(markup));
  }

  mount(host, [
    el("header", {}, [
      el("span", {
        className: "badge " + (style.category === "event_driven" ? "tone_stream" : "tone_client"),
        text: style.category === "event_driven" ? "server or peer initiates" : "client initiates",
      }),
      el("h1", { text: style.name }),
      el("p", { className: "hero_lede", text: style.tagline }),
      el("p", { text: style.description }),
    ]),

    section("01", "How it flows", figure),

    section(
      "02",
      "What it is used for",
      el("div", { className: "grid_two" }, [
        bulletPanel("Fits well", style.used_for),
        el("div", {}, [
          bulletPanel("Strengths", style.strengths),
          bulletPanel("Costs", style.tradeoffs),
        ]),
      ])
    ),

    section(
      "03",
      "The HTTP request",
      el("div", {}, [
        el("div", { className: "panel" }, [
          el("p", { text: style.http.transport }),
          el("h3", { text: "Methods" }),
          el("ul", { className: "taglist" }, style.http.methods.map((item) => el("li", { text: item }))),
          el("h3", { className: "stack_top", text: "Request headers" }),
          el(
            "ul",
            { className: "taglist" },
            style.http.request_headers.map((item) => el("li", { text: item }))
          ),
          el("h3", { className: "stack_top", text: "Response headers" }),
          el(
            "ul",
            { className: "taglist" },
            style.http.response_headers.map((item) => el("li", { text: item }))
          ),
        ]),
        el("div", { className: "grid_two stack_top" }, [
          transcript("request", style.http.sample_request),
          transcript("response", style.http.sample_response),
        ]),
        el("div", { className: "panel stack_top" }, [
          el("h3", { text: "Status codes you will meet" }),
          table(
            ["Code", "Meaning"],
            style.http.status_codes.map((item) => [item.code, item.meaning])
          ),
        ]),
      ])
    ),

    section(
      "04",
      "Authentication and authorization",
      el("div", {}, [
        el("div", { className: "notice", text: style.auth.summary }),
        el("div", { className: "panel stack_top" }, [
          el("h3", { text: "Credential schemes" }),
          table(
            ["Scheme", "Carried as", "Note"],
            style.auth.schemes.map((item) => [item.name, item.header, item.note])
          ),
        ]),
        el("div", { className: "panel stack_top" }, [
          el("h3", { text: "OAuth flows" }),
          table(
            ["Flow", "When", "How it runs"],
            style.auth.oauth_flows.map((item) => [item.name, item.when, item.steps])
          ),
        ]),
        el("div", { className: "grid_two stack_top" }, [
          bulletPanel("Authorization decisions", style.auth.authorization),
          bulletPanel("Hardening", style.auth.hardening),
        ]),
      ])
    ),

    section(
      "05",
      "Live endpoints used below",
      el("div", { className: "panel" }, [
        table(
          ["Endpoint", "Address", "Credential"],
          style.live_endpoints.map((item) => [item.name, item.url, item.auth])
        ),
      ])
    ),

    section(
      "06",
      "Run it against this app",
      el("div", {}, [
        el("div", { className: "notice", text: style.playground.summary }),
        el("div", { className: "panel stack_top" }, [
          el("h3", { text: "Playground base address" }),
          el("ul", { className: "taglist" }, [el("li", { text: style.playground.base })]),
          el(
            "ul",
            { className: "flowlist stack_top" },
            style.playground.state.map((item) => el("li", { text: item }))
          ),
        ]),
        el("div", { className: "runner_layout stack_top" }, [
          el("div", { className: "runner_commands" }, [commandBrowser(style.local_commands, runHere)]),
          el("div", { className: "runner_sticky" }, [terminal.element]),
        ]),
      ])
    ),

    section("07", "The same shapes against public endpoints", commandBrowser(style.commands, null)),
  ]);
}
