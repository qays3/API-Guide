import { el } from "../dom.js";

export function mountScrollProgress(host) {
  const bar = el("div", { className: "scroll_progress", attrs: { "aria-hidden": "true" } });
  host.appendChild(bar);

  let queued = false;

  function paint() {
    queued = false;
    const doc = document.documentElement;
    const scrolled = doc.scrollTop || document.body.scrollTop;
    const height = doc.scrollHeight - doc.clientHeight;
    const ratio = height > 0 ? Math.min(scrolled / height, 1) : 0;
    bar.style.width = (ratio * 100).toFixed(2) + "%";
  }

  function schedule() {
    if (queued) {
      return;
    }
    queued = true;
    window.requestAnimationFrame(paint);
  }

  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule, { passive: true });
  paint();
  return schedule;
}
