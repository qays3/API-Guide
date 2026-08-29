import { el } from "../dom.js";

function line(width) {
  return el("div", { className: "skeleton skeleton_line " + width });
}

export function skeletonCard() {
  return el("div", { className: "skeleton_card" }, [
    el("div", { className: "skeleton skeleton_title" }),
    line("w90"),
    line("w70"),
    el("div", { className: "skeleton_row" }, [
      el("div", { className: "skeleton skeleton_chip" }),
      el("div", { className: "skeleton skeleton_chip" }),
    ]),
    el("div", { className: "skeleton skeleton_block" }),
  ]);
}

export function skeletonHome() {
  return el("div", {}, [
    el("div", { className: "skeleton skeleton_title" }),
    line("w90"),
    line("w70"),
    line("w50"),
    el("div", { className: "grid_cards stack_top_lg" }, [
      skeletonCard(),
      skeletonCard(),
      skeletonCard(),
      skeletonCard(),
    ]),
  ]);
}

export function skeletonDetail() {
  return el("div", {}, [
    el("div", { className: "skeleton skeleton_chip" }),
    el("div", { className: "skeleton skeleton_title stack_top" }),
    line("w90"),
    line("w90"),
    line("w50"),
    el("div", { className: "skeleton skeleton_block tall" }),
    el("div", { className: "grid_two" }, [skeletonCard(), skeletonCard()]),
  ]);
}

export function skeletonList(count) {
  const rows = [];
  for (let index = 0; index < count; index += 1) {
    rows.push(skeletonCard());
  }
  return el("div", { className: "grid_two" }, rows);
}
