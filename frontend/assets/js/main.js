import { ApiError } from "./api.js";
import { el, mount } from "./dom.js";
import { mountScrollProgress } from "./components/scrollbar.js";
import { renderTopbar } from "./components/topbar.js";
import { createRouter, currentPath } from "./router.js";
import { consoleView } from "./views/console.js";
import { homeView } from "./views/home.js";
import { missingView } from "./views/missing.js";
import { styleView } from "./views/style.js";
import { toolsView } from "./views/tools.js";

const view = document.getElementById("view");
const topbar = document.getElementById("topbar");

function guard(handler) {
  return async (...params) => {
    try {
      await handler(...params);
      window.scrollTo({ top: 0, behavior: "auto" });
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something failed while loading this page.";
      mount(
        view,
        el("div", { className: "empty_state" }, [
          el("h1", { text: "This page did not load" }),
          el("p", { text: message }),
          el("p", {}, [el("a", { text: "Back to the overview", attrs: { href: "#/" } })]),
        ])
      );
    }
  };
}

const router = createRouter(
  [
    { pattern: /^\/$/, handler: guard(() => homeView(view)) },
    { pattern: /^\/styles\/([a-z]{2,20})$/, handler: guard((slug) => styleView(view, slug)) },
    { pattern: /^\/tools$/, handler: guard(() => toolsView(view)) },
    { pattern: /^\/terminal$/, handler: guard(() => consoleView(view)) },
  ],
  guard(() => missingView(view))
);

const refreshProgress = mountScrollProgress(document.body);

renderTopbar(topbar, currentPath());
router.start((path) => {
  renderTopbar(topbar, path);
  refreshProgress();
});
