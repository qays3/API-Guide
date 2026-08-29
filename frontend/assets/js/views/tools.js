import { api } from "../api.js";
import { el, mount } from "../dom.js";
import { codeblock } from "../components/codeblock.js";
import { createTerminal } from "../components/terminal.js";
import { skeletonList } from "../components/skeleton.js";

function flagCard(flag, onRun) {
  return el("article", { className: "command" }, [
    el("div", { className: "command_meta" }, [
      el("span", { className: "flag_name", text: flag.flag }),
    ]),
    el("p", { className: "command_note", text: flag.purpose }),
    flag.example
      ? codeblock("example", flag.example, null, { onRun: flag.runnable && onRun ? onRun : null })
      : null,
    flag.retrieves ? el("p", { className: "command_note", text: "Returns: " + flag.retrieves }) : null,
    flag.example && !flag.runnable
      ? el("p", { className: "command_note", text: "This one belongs to a real shell, so the terminal cannot run it." })
      : null,
  ]);
}

function toolPanel(tool, onRun) {
  return el("div", {}, [
    el("div", { className: "panel" }, [
      el("p", { text: tool.summary }),
      el("p", { className: "command_note", text: tool.version_hint }),
      el("div", { className: "grid_two stack_top" }, [
        el("div", {}, [
          el("h3", { text: "Strengths" }),
          el("ul", { className: "flowlist" }, tool.strengths.map((item) => el("li", { text: item }))),
        ]),
        el("div", {}, [
          el("h3", { text: "Limits" }),
          el("ul", { className: "flowlist" }, tool.limits.map((item) => el("li", { text: item }))),
        ]),
      ]),
    ]),
    ...tool.features.map((group) =>
      el("section", { className: "section" }, [
        el("div", { className: "section_head" }, [
          el("span", { className: "section_index", text: group.group }),
        ]),
        el("div", {}, group.flags.map((flag) => flagCard(flag, onRun))),
      ])
    ),
  ]);
}

export async function toolsView(host) {
  mount(host, skeletonList(2));

  const tools = await api.tools();
  const terminal = createTerminal("flag terminal");
  const runHere = (command) => terminal.run(command);

  let active = tools[0].key;
  const body = el("div", { className: "runner_commands" });

  function paint() {
    const tool = tools.find((item) => item.key === active);
    mount(body, [toolPanel(tool, runHere)]);
  }

  const tabs = el(
    "div",
    { className: "tabs switch", attrs: { role: "tablist" } },
    tools.map((tool) =>
      el("button", {
        className: "tab" + (tool.key === active ? " is_active" : ""),
        text: tool.name,
        attrs: { type: "button", role: "tab" },
        dataset: { tool: tool.key },
      })
    )
  );

  tabs.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button || !button.dataset.tool) {
      return;
    }
    active = button.dataset.tool;
    Array.from(tabs.children).forEach((child) => {
      child.classList.toggle("is_active", child.dataset.tool === active);
    });
    paint();
  });

  paint();

  mount(host, [
    el("header", {}, [
      el("p", { className: "hero_eyebrow", text: "flag reference" }),
      el("h1", { text: "curl and wget" }),
      el("p", {
        className: "hero_lede",
        text:
          "Only the flags that come up while building an API, each with an example you can run against this "
          + "app. Switch between the two clients and press Run here to see what the flag actually returns.",
      }),
      tabs,
    ]),
    el("div", { className: "runner_layout" }, [body, el("div", { className: "runner_sticky" }, [terminal.element])]),
  ]);
}
