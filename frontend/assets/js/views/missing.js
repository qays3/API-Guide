import { el, mount } from "../dom.js";

export function missingView(host, message) {
  mount(
    host,
    el("div", { className: "empty_state" }, [
      el("h1", { text: "Nothing here" }),
      el("p", { text: message || "That address is not part of the guide." }),
      el("p", {}, [el("a", { text: "Return to the overview", attrs: { href: "#/" } })]),
    ])
  );
}
