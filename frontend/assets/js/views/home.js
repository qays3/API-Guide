import { api } from "../api.js";
import { el, mount, svgFromMarkup } from "../dom.js";
import { transcript } from "../components/codeblock.js";
import { diagramMarkup } from "../components/diagrams.js";
import { skeletonHome } from "../components/skeleton.js";

const SAMPLE = [
  "$ curl --silent --show-error --get \\",
  "    https://jsonplaceholder.typicode.com/posts \\",
  "    --data-urlencode userId=1 --data-urlencode _limit=1",
  "",
  "[",
  "  {",
  "    \"userId\": 1,",
  "    \"id\": 1,",
  "    \"title\": \"sunt aut facere repellat\",",
  "    \"body\": \"quia et suscipit suscipit\"",
  "  }",
  "]",
  "",
  "$ wget --quiet --output-document=- \\",
  "    https://countries.trevorblades.com/graphql \\",
  "    --method=POST --header='Content-Type: application/json' \\",
  "    --body-data='{\"query\":\"{country(code:\\\"JO\\\"){name capital}}\"}'",
  "",
  "{\"data\":{\"country\":{\"name\":\"Jordan\",\"capital\":\"Amman\"}}}",
].join("\n");

function styleCard(style, categoryName) {
  const figure = el("div", { className: "card_figure" });
  const markup = diagramMarkup(style.diagram);
  if (markup) {
    figure.appendChild(svgFromMarkup(markup));
  }

  return el("a", { className: "card", attrs: { href: "#/styles/" + style.slug } }, [
    el("div", { className: "card_title" }, [
      el("h3", { text: style.name }),
      el("span", {
        className: "badge " + (style.category === "event_driven" ? "tone_stream" : "tone_client"),
        text: style.category === "event_driven" ? "server first" : "client first",
      }),
    ]),
    el("p", { text: style.tagline }),
    el("span", { className: "brand_tag", text: categoryName }),
    figure,
  ]);
}

export async function homeView(host) {
  mount(host, skeletonHome());

  const catalog = await api.catalog();
  const names = new Map(catalog.categories.map((item) => [item.key, item.name]));

  const sections = catalog.categories.map((category) => {
    const styles = catalog.styles.filter((style) => style.category === category.key);
    return el("section", { className: "section" }, [
      el("div", { className: "section_head" }, [
        el("span", { className: "section_index", text: category.name }),
        el("span", { className: "brand_tag", text: category.note }),
      ]),
      el(
        "div",
        { className: "grid_cards" },
        styles.map((style) => styleCard(style, names.get(style.category) || ""))
      ),
    ]);
  });

  mount(host, [
    el("section", { className: "hero" }, [
      el("div", {}, [
        el("p", { className: "hero_eyebrow", text: "four ways to move data" }),
        el("h1", { text: "APIs Guide" }),
        el("p", {
          className: "hero_lede",
          text:
            "Read how REST, GraphQL, Webhooks and WebSockets differ, then copy a command that runs against a "
            + "live public endpoint and prints real data in your terminal.",
        }),
        el("ul", { className: "flowlist" }, [
          el("li", { text: "Every curl and wget command here is complete and ready to paste." }),
          el("li", { text: "Each style comes with its request shape, its status codes and its auth model." }),
          el("li", { text: "The playground answers real calls, so you can run the commands without leaving the page." }),
        ]),
        el("p", {}, [
          el("a", { className: "console_run", text: "Open the terminal", attrs: { href: "#/terminal" } }),
        ]),
      ]),
      transcript("terminal", SAMPLE),
    ]),
    ...sections,
  ]);
}
