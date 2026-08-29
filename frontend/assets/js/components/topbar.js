import { el, mount } from "../dom.js";

const LINKS = [
  { href: "#/", label: "Overview" },
  { href: "#/styles/rest", label: "REST" },
  { href: "#/styles/graphql", label: "GraphQL" },
  { href: "#/styles/webhooks", label: "Webhooks" },
  { href: "#/styles/websockets", label: "WebSockets" },
  { href: "#/tools", label: "curl and wget" },
  { href: "#/terminal", label: "Terminal" },
];

export function renderTopbar(host, activePath) {
  const nav = el(
    "nav",
    { className: "mainnav", attrs: { "aria-label": "Sections" } },
    LINKS.map((link) => {
      const active = link.href === "#" + activePath;
      return el("a", {
        className: "navlink" + (active ? " is_active" : ""),
        text: link.label,
        attrs: { href: link.href, "aria-current": active ? "page" : null },
      });
    })
  );

  mount(
    host,
    el("div", { className: "topbar_inner" }, [
      el("a", { className: "brand", attrs: { href: "#/" } }, [
        el("img", {
          className: "brand_mark",
          attrs: { src: "assets/img/logo.png", alt: "APIs Guide", width: "34", height: "34" },
        }),
        el("span", {}, [
          el("span", { className: "brand_name", text: "APIs Guide" }),
          el("span", { className: "brand_tag", text: "request, stream, verify" }),
        ]),
      ]),
      nav,
    ])
  );
}
