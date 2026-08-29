export function el(tag, options = {}, children = []) {
  const node = document.createElement(tag);
  const { className, text, attrs, dataset, on } = options;

  if (className) {
    node.className = className;
  }
  if (typeof text === "string" || typeof text === "number") {
    node.textContent = String(text);
  }
  if (attrs) {
    Object.entries(attrs).forEach(([key, value]) => {
      if (value !== null && value !== undefined) {
        node.setAttribute(key, String(value));
      }
    });
  }
  if (dataset) {
    Object.entries(dataset).forEach(([key, value]) => {
      node.dataset[key] = String(value);
    });
  }
  if (on) {
    Object.entries(on).forEach(([event, handler]) => {
      node.addEventListener(event, handler);
    });
  }
  append(node, children);
  return node;
}

export function append(parent, children) {
  const list = Array.isArray(children) ? children : [children];
  list.forEach((child) => {
    if (child === null || child === undefined || child === false) {
      return;
    }
    parent.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
  });
  return parent;
}

export function clear(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
  return node;
}

export function mount(node, children) {
  clear(node);
  return append(node, children);
}

export function svgFromMarkup(markup) {
  const parsed = new DOMParser().parseFromString(markup, "image/svg+xml");
  const root = parsed.documentElement;
  if (root.nodeName === "parsererror") {
    return el("div", { className: "notice", text: "The diagram failed to render." });
  }
  return document.importNode(root, true);
}
