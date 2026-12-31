import { useEffect, useMemo, useState } from "react";
import { TableView, USUAL_SIZE, type Chosen, type Column, type Look, type Part } from "./TableView";

type Value = string | number;

/** A column that says by what it's sorted. Without `by`, it can't be sorted. */
export interface ListColumn<T> extends Omit<Column<T>, "sort"> {
  by?: (row: T) => Value;
}

type View<T> = NonNullable<Look<T>["views"]>[number] & { fits: (row: T) => boolean };
type Filter<T> = NonNullable<Look<T>["filters"]>[number] & { of: (row: T) => string };

interface Props<T> extends Omit<Look<T>, "columns" | "views" | "filters"> {
  rows: T[];
  columns: ListColumn<T>[];
  views?: View<T>[];
  filters?: Filter<T>[];
  /** All words of an entry that the search looks in. */
  words: (row: T) => string;
  /** The title of the column that it starts with. */
  sort: { by: string; down?: boolean };
}

// Made once: making it for each comparison is slow in a long list.
const words = new Intl.Collator(undefined, { numeric: true, sensitivity: "base" });
const compare = (a: Value, b: Value) =>
  typeof a === "number" && typeof b === "number"
    ? a - b
    : words.compare(String(a), String(b));

/** Searches, filters and sorts, and gives back one page. */
export function cut<T>(props: Pick<Props<T>, "rows" | "columns" | "views" | "filters" | "words">, chosen: Chosen): Part<T> {
  const { rows, columns, views = [], filters = [], words } = props;
  // Each word that was typed has to be there, in any order.
  const wanted = chosen.search.toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const view = views.find((one) => one.value === chosen.view);
  const found = rows.filter((row) => {
    const all = wanted.length ? words(row).toLocaleLowerCase() : "";
    return (
      wanted.every((word) => all.includes(word)) &&
      (!view || view.fits(row)) &&
      filters.every(({ name, of }) => !chosen.filters[name]?.length || chosen.filters[name].includes(of(row)))
    );
  });
  const by = columns.find((column) => column.title === chosen.sort)?.by;
  if (by) {
    const way = chosen.down ? -1 : 1;
    found.sort((a, b) => way * compare(by(a), by(b)));
  }
  // The page may be gone, such as after its last entry was deleted.
  const page = Math.min(Math.max(1, chosen.page), Math.max(1, Math.ceil(found.length / chosen.size)));
  return {
    rows: found.slice((page - 1) * chosen.size, page * chosen.size),
    found: found.length,
    total: rows.length,
    page,
    size: chosen.size,
    counts: Object.fromEntries(views.map((one) => [one.value, rows.filter(one.fits).length])),
  };
}

/**
 * A list whose entries are all in this browser. It looks and works like the list of a product
 * with a server. What somebody chose stays with this step of the browser's history, so that
 * "Back" and a reload lead to the same list. The menu leads to a fresh one.
 */
export function ListTable<T extends { id: string | number }>(props: Props<T>) {
  const { rows, columns, views, filters, words, sort, ...look } = props;
  const name = `list ${look.label}`;
  const [chosen, setChosen] = useState<Chosen>(() => {
    const before = window.history.state as Record<string, Chosen> | null;
    return (
      before?.[name] ?? {
        search: "",
        view: views?.[0]?.value,
        filters: {},
        sort: sort.by,
        down: !!sort.down,
        page: 1,
        size: USUAL_SIZE,
      }
    );
  });
  useEffect(() => {
    window.history.replaceState({ ...window.history.state, [name]: chosen }, "");
  }, [name, chosen]);
  const part = useMemo(
    () => cut({ rows, columns, views, filters, words }, chosen),
    [rows, columns, views, filters, words, chosen],
  );
  return (
    <TableView
      {...look}
      columns={columns.map((column) => ({ ...column, sort: column.by && column.title }))}
      views={views}
      filters={filters}
      chosen={chosen}
      choose={(change) => setChosen((before) => ({ ...before, page: 1, ...change }))}
      data={part}
    />
  );
}
