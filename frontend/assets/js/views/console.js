import { api } from "../api.js";
import { el, mount } from "../dom.js";
import { codeblock } from "../components/codeblock.js";
import { createTerminal } from "../components/terminal.js";
import { skeletonList } from "../components/skeleton.js";

const ORDER = ["rest", "graphql", "webhooks", "websockets"];

function switchTabs(items, current, onPick) {
  const tabs = el(
    "div",
    { className: "tabs switch", attrs: { role: "tablist" } },
    items.map((item) =>
      el("button", {
        className: "tab" + (item.key === current ? " is_active" : ""),
        text: item.label,
        attrs: { type: "button", role: "tab" },
        dataset: { key: item.key },
      })
    )
  );

  tabs.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button || !button.dataset.key) {
      return;
    }
    Array.from(tabs.children).forEach((child) => {
      child.classList.toggle("is_active", child.dataset.key === button.dataset.key);
    });
    onPick(button.dataset.key);
  });

  return tabs;
}

export async function consoleView(host) {
  mount(host, skeletonList(2));

  const catalog = await api.catalog();
  const slugs = ORDER.filter((slug) => catalog.styles.some((style) => style.slug === slug));
  const styles = await Promise.all(slugs.map((slug) => api.style(slug)));

  const terminal = createTerminal("apis guide terminal");
  const runHere = (command) => terminal.run(command);

  let activeStyle = styles[0].slug;
  let activeTool = "curl";

  const list = el("div", { className: "runner_commands" });

  function paint() {
    const style = styles.find((item) => item.slug === activeStyle);
    const commands = style.local_commands.filter((command) => command.tool === activeTool);
    mount(list, [
      el("div", { className: "notice", text: style.playground.summary }),
      commands.length === 0
        ? el("p", { className: "command_note", text: "This style has no " + activeTool + " example yet." })
        : null,
      ...commands.map((command) =>
        el("article", { className: "command" }, [
          el("div", { className: "command_meta" }, [
            el("span", { className: "badge tone_" + command.tool, text: command.tool }),
            el("h3", { text: command.title }),
          ]),
          el("p", { className: "command_note", text: command.intent }),
          codeblock(command.tool + " command", command.command, command.tool, { onRun: runHere }),
          el("p", { className: "command_note", text: "Returns: " + command.retrieves }),
        ])
      ),
    ]);
  }

  const styleTabs = switchTabs(
    styles.map((style) => ({ key: style.slug, label: style.name })),
    activeStyle,
    (key) => {
      activeStyle = key;
      paint();
    }
  );

  const toolTabs = switchTabs(
    [
      { key: "curl", label: "curl" },
      { key: "wget", label: "wget" },
    ],
    activeTool,
    (key) => {
      activeTool = key;
      paint();
    }
  );

  paint();

  mount(host, [
    el("header", {}, [
      el("p", { className: "hero_eyebrow", text: "live playground" }),
      el("h1", { text: "Terminal" }),
      el("p", {
        className: "hero_lede",
        text:
          "Every command below calls this app on 127.0.0.1 and returns data the backend generated for you. "
          + "Press Run here, or type your own curl or wget line at the prompt.",
      }),
      el("ul", { className: "flowlist" }, [
        el("li", { text: "Only addresses under /api/v1 on this app will run, which keeps the page from becoming a proxy." }),
        el("li", { text: "Tokens, inbox identifiers and stream tickets are captured and replaced in later commands." }),
        el("li", { text: "A ws address opens a real socket, and stop closes it." }),
      ]),
    ]),
    el("section", { className: "section" }, [
      el("div", { className: "switch_row" }, [
        el("div", {}, [
          el("span", { className: "section_index", text: "style" }),
          styleTabs,
        ]),
        el("div", {}, [
          el("span", { className: "section_index", text: "client" }),
          toolTabs,
        ]),
      ]),
      el("div", { className: "runner_layout" }, [list, el("div", { className: "runner_sticky" }, [terminal.element])]),
    ]),
  ]);

  terminal.focus();
}
