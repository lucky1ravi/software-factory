import { useEffect, useState, type ReactNode } from "react";

export interface Column<T> {
  key: string;
  title: string;
  /** What the column sorts by. A column without it can't be sorted. */
  sort?: (row: T) => string | number;
  show: (row: T) => ReactNode;
  /** Numbers line up on the right. */
  number?: boolean;
}

export interface Filter<T> {
  key: string;
  label: string;
  options: { value: string; label: string }[];
  /** Not needed where the server does the filtering. */
  match?: (row: T, value: string) => boolean;
}

interface Props<T> {
  /** Names the table, and where its search and page are remembered. */
  name: string;
  /** All the rows. Not given where the server pages them. */
  rows?: T[];
  /** Asks the server for one page. Whether a table has it never changes. */
  source?: (view: TableView) => { data?: { rows: T[]; total: number; page: number }; error: Error | null };
  columns: Column<T>[];
  id: (row: T) => string;
  /** The words that the search box looks through. */
  words: (row: T) => string;
  filters?: Filter<T>[];
  start: { key: string; down: boolean };
  empty: string;
}

export interface TableView {
  words: string;
  chosen: Record<string, string>;
  key: string;
  down: boolean;
  page: number;
  size: number;
}

const SIZES = [25, 50, 100];

function remembered(name: string, first: TableView): TableView {
  try {
    return { ...first, ...(JSON.parse(sessionStorage.getItem(`table:${name}`) ?? "{}") as Partial<TableView>) };
  } catch {
    return first;
  }
}

/** A list that stays usable with thousands of rows: searched, filtered, sorted and in pages. */
const noSource = () => ({ data: undefined, error: null });

export default function DataTable<T>({ name, rows = [], source, columns, id, words, filters = [], start, empty }: Props<T>) {
  const [view, setView] = useState<TableView>(() =>
    remembered(name, { words: "", chosen: {}, key: start.key, down: start.down, page: 0, size: SIZES[0]! }),
  );
  useEffect(() => {
    try {
      sessionStorage.setItem(`table:${name}`, JSON.stringify(view));
    } catch {
      // Without storage the list just starts afresh next time.
    }
  }, [name, view]);
  // Looking for something else starts at the first page.
  const change = (part: Partial<TableView>) => setView((before) => ({ ...before, page: 0, ...part }));
  const wanted = view.words.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const server = (source ?? noSource)(view) as ReturnType<NonNullable<Props<T>["source"]>>;
  const found = source ? [] : rows.filter((row) => {
    const text = words(row).toLowerCase();
    return (
      wanted.every((word) => text.includes(word)) &&
      filters.every((filter) => !view.chosen[filter.key] || filter.match?.(row, view.chosen[filter.key]!) !== false)
    );
  });
  const by = columns.find((column) => column.key === view.key)?.sort;
  if (by && !source) {
    const way = view.down ? -1 : 1;
    found.sort((a, b) => {
      const [x, y] = [by(a), by(b)];
      const order = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y));
      // Rows that are equal keep a steady order, by their names.
      return order * way || id(a).localeCompare(id(b));
    });
  }
  const total = source ? (server.data?.total ?? 0) : found.length;
  const pages = Math.max(1, Math.ceil(total / view.size));
  // The list may have become shorter than the page that was open.
  const page = source ? (server.data?.page ?? 0) : Math.min(view.page, pages - 1);
  const shown = source ? (server.data?.rows ?? []) : found.slice(page * view.size, (page + 1) * view.size);
  const step = "min-h-9 rounded-md border border-rule px-3 font-semibold disabled:opacity-40";
  return (
    <div className="overflow-hidden rounded-xl border border-rule bg-sheet">
      <div className="flex flex-wrap items-end gap-3 border-b border-rule p-3">
        <label className="min-w-56 flex-1 text-sm font-semibold">
          Search
          <input type="search" value={view.words} onChange={(e) => change({ words: e.target.value })} className="mt-1 font-normal" />
        </label>
        {filters.map((filter) => (
          <label key={filter.key} className="w-44 text-sm font-semibold">
            {filter.label}
            <select
              value={view.chosen[filter.key] ?? ""}
              onChange={(e) => change({ chosen: { ...view.chosen, [filter.key]: e.target.value } })}
              className="mt-1 font-normal"
            >
              <option value="">All</option>
              {filter.options.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </label>
        ))}
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-soft text-mute">
            <tr>
              {columns.map((column) => (
                <th
                  key={column.key}
                  scope="col"
                  aria-sort={view.key === column.key ? (view.down ? "descending" : "ascending") : undefined}
                  className={`px-3 py-2 font-semibold whitespace-nowrap ${column.number ? "text-right" : ""}`}
                >
                  {column.sort ? (
                    <button
                      type="button"
                      onClick={() => change({ key: column.key, down: view.key === column.key ? !view.down : Boolean(column.number) })}
                      className="font-semibold"
                    >
                      {column.title}
                      <span aria-hidden="true"> {view.key === column.key ? (view.down ? "↓" : "↑") : "↕"}</span>
                    </button>
                  ) : (
                    column.title
                  )}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {shown.map((row) => (
              <tr key={id(row)} className="border-t border-rule hover:bg-soft">
                {columns.map((column) => (
                  <td key={column.key} className={`px-3 py-2 align-top ${column.number ? "text-right whitespace-nowrap tabular-nums" : ""}`}>
                    {column.show(row)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {server.error && <p role="alert" className="p-4 text-warn">{server.error.message}</p>}
      {source && !server.data && !server.error && <p role="status" className="p-4 text-mute">Reading…</p>}
      {total === 0 && (!source || server.data) && (
        <p className="p-4 text-mute">{view.words || Object.values(view.chosen).some(Boolean) || rows.length ? "Nothing matches." : empty}</p>
      )}
      <div className="flex flex-wrap items-center gap-3 border-t border-rule p-3 text-sm">
        <p role="status" className="text-mute">
          {total ? `${page * view.size + 1} to ${page * view.size + shown.length} of ${total}` : "0 rows"}
        </p>
        <label className="ml-auto flex items-center gap-2">
          Rows
          <select value={view.size} onChange={(e) => change({ size: Number(e.target.value) })} className="w-auto">
            {SIZES.map((size) => (
              <option key={size} value={size}>{size}</option>
            ))}
          </select>
        </label>
        <button type="button" className={step} disabled={page === 0} onClick={() => change({ page: page - 1 })}>Previous</button>
        <span>Page {page + 1} of {pages}</span>
        <button type="button" className={step} disabled={page >= pages - 1} onClick={() => change({ page: page + 1 })}>Next</button>
      </div>
    </div>
  );
}
