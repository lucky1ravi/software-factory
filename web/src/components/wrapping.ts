import type { ExtraProps } from "react-markdown";

type Element = NonNullable<ExtraProps["node"]>;
type Part = Element["children"][number];
interface Parent {
  children: Part[];
}

/** A column stays on one line if nothing in it has more letters than this. */
const SHORT = 24;
/** All such columns together have no more letters than this, or the others get no room. */
const TOGETHER = 64;
/** A longer word would take the room of the other columns, so it may break anywhere. */
const LONG = /\S{41}/;
/** A name with a number, such as REQ-12 or REQ-1.a. A browser may break it after its hyphen. */
const NAME = /\b([A-Z]+-\d+(?:\.\w+)*)/;

const words = (it: Part): string => (it.type === "text" ? it.value : it.type === "element" ? it.children.map(words).join("") : "");

const all = (it: Parent, ...tags: string[]): Element[] =>
  it.children.flatMap((one) => (one.type !== "element" ? [] : tags.includes(one.tagName) ? [one] : all(one, ...tags)));

const mark = (it: Element, look: string) => {
  it.properties.className = [look];
};

function keepNames(it: Parent) {
  it.children = it.children.flatMap((one): Part[] => {
    if (one.type === "element") keepNames(one);
    if (one.type !== "text" || !NAME.test(one.value)) return [one];
    // Every second part is a name.
    return one.value.split(NAME).map((value, at) =>
      at % 2 ? { type: "element", tagName: "span", properties: { className: ["whitespace-nowrap"] }, children: [{ type: "text", value }] } : { type: "text", value },
    );
  });
}

function shareOut(table: Element) {
  const rows = all(table, "tr").map((row) => all(row, "th", "td"));
  const columns = (rows[0] ?? []).map((_, at) => rows.flatMap((row) => row[at] ?? []));
  const longest = columns.map((cells) => Math.max(...cells.map((cell) => words(cell).length)));
  const short = longest.filter((letters) => letters <= SHORT);
  const fits = short.reduce((sum, letters) => sum + letters, 0) <= TOGETHER;
  columns.forEach((cells, at) => {
    for (const cell of cells) {
      // On a phone, a short column may break as well. Otherwise the table would be too wide.
      if (fits && longest[at]! <= SHORT) mark(cell, "@2xl:whitespace-nowrap");
      else if (LONG.test(words(cell))) mark(cell, "wrap-anywhere");
    }
  });
}

/** Says where the lines of a text may end, so that a browser uses the room well. */
export const wrapping = () => (text: Parent) => {
  for (const table of all(text, "table")) shareOut(table);
  keepNames(text);
};
