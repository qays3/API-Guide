import { el } from "../dom.js";

const PIECE = /("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|\s+|[^\s]+)/g;

function classify(piece, isFirst) {
  const bare = piece.replace(/^['"]|['"]$/g, "");
  if (isFirst && /^(curl|wget)$/.test(piece)) {
    return "tok_tool";
  }
  if (piece === "\\") {
    return "tok_break";
  }
  if (/^-/.test(piece)) {
    return "tok_flag";
  }
  if (/^\$\{?[A-Z_]+\}?$/.test(bare) || /\$\{?[A-Z_]{2,}\}?/.test(bare)) {
    return "tok_var";
  }
  if (/^(https?|wss?):\/\//.test(bare)) {
    return "tok_url";
  }
  if (/^['"]/.test(piece)) {
    return "tok_string";
  }
  if (/^(GET|POST|PUT|PATCH|DELETE|HEAD)$/.test(bare)) {
    return "tok_method";
  }
  return "tok_plain";
}

export function highlight(source) {
  const fragment = document.createDocumentFragment();
  const lines = String(source).split("\n");

  lines.forEach((line, lineIndex) => {
    let seenWord = false;
    const pieces = line.match(PIECE) || [];
    pieces.forEach((piece) => {
      if (/^\s+$/.test(piece)) {
        fragment.appendChild(document.createTextNode(piece));
        return;
      }
      const tone = classify(piece, !seenWord && lineIndex === 0);
      seenWord = true;
      fragment.appendChild(el("span", { className: tone, text: piece }));
    });
    if (lineIndex < lines.length - 1) {
      fragment.appendChild(document.createTextNode("\n"));
    }
  });

  return fragment;
}

async function copy(source, button) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(source);
    } else {
      throw new Error("clipboard unavailable");
    }
    button.textContent = "Copied";
    button.classList.add("is_done");
  } catch (error) {
    button.textContent = "Select and copy";
  }
  window.setTimeout(() => {
    button.textContent = "Copy";
    button.classList.remove("is_done");
  }, 2200);
}

export function codeblock(label, source, tone, options) {
  const settings = options || {};
  const actions = [];

  if (settings.onRun) {
    const runButton = el("button", {
      className: "copy_button is_run",
      text: "Run here",
      attrs: { type: "button", "aria-label": "Run this command in the terminal" },
    });
    runButton.addEventListener("click", () => settings.onRun(source));
    actions.push(runButton);
  }

  const copyButton = el("button", {
    className: "copy_button",
    text: "Copy",
    attrs: { type: "button", "aria-label": "Copy the command" },
  });
  copyButton.addEventListener("click", () => copy(source, copyButton));
  actions.push(copyButton);

  const code = el("code", {});
  code.appendChild(highlight(source));

  return el("div", { className: "codeblock" }, [
    el("div", { className: "codeblock_head" }, [
      el("span", { className: "badge " + (tone ? "tone_" + tone : ""), text: label }),
      el("div", { className: "codeblock_actions" }, actions),
    ]),
    el("pre", { className: "codeblock_body" }, [code]),
  ]);
}

export function transcript(label, body) {
  return el("div", { className: "hero_terminal" }, [
    el("div", { className: "terminal_bar" }, [
      el("span", { className: "terminal_dot" }),
      el("span", { className: "terminal_dot" }),
      el("span", { className: "terminal_dot" }),
      el("span", { text: label }),
    ]),
    el("pre", { className: "terminal_body", text: body }),
  ]);
}
