import { Fragment, useEffect, useState, type ReactNode } from "react";

import Button from "./Button";
import { download, toCsv } from "./csv";
import Icon from "./Icon";

export interface Column<T> {
  key: string;
  title: string;
  /** What the column sorts by. A column without it can't be sorted. */
  sort?: (row: T) => string | number;
  show: (row: T) => ReactNode;
  /** What a file of the list holds for it, where that isn't what it sorts by. */
  text?: (row: T) => string | number;
  /** Numbers line up on the right. */
  number?: boolean;
  /** What is short stays on one line, such as a time. */
  short?: boolean;
  /** What the row is about. It keeps enough room to be read on a phone. */
  main?: boolean;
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
  /** For a table that the server pages: every row that matches, for a file of them. */
  all?: (view: TableView) => Promise<T[]>;
  columns: Column<T>[];
  id: (row: T) => string;
  /** The words that the search box looks through. */
  words: (row: T) => string;
  filters?: Filter<T>[];
  start: { key: string; down: boolean };
  empty: string;
  /** What a row holds in full. It opens under the row. */
  detail?: (row: T) => ReactNode;
  /** Lets rows be ticked, to do one thing with several of them. */
  select?: { can: (row: T) => boolean; label: (row: T) => string; bar: (chosen: T[], clear: () => void) => ReactNode };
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

const noSource = () => ({ data: undefined, error: null });

/** A list that stays usable with thousands of rows: searched, filtered, sorted and in pages. */
export default function DataTable<T>({ name, rows = [], source, all, columns, id, words, filters = [], start, empty, detail, select }: Props<T>) {
  const [open, setOpen] = useState("");
  const [ticked, setTicked] = useState<ReadonlySet<string>>(new Set());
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
  // Only what is still in the list, and can still be ticked, counts as chosen.
  const chosen = select ? found.filter((row) => ticked.has(id(row)) && select.can(row)) : [];
  const tickable = select ? shown.filter(select.can) : [];
  const allTicked = tickable.length > 0 && tickable.every((row) => ticked.has(id(row)));
  const tick = (rows: T[], on: boolean) =>
    setTicked((before) => {
      const after = new Set(before);
      for (const row of rows) after[on ? "add" : "delete"](id(row));
      return after;
    });
  const span = columns.length + (select ? 1 : 0) + (detail ? 1 : 0);
  const [exporting, setExporting] = useState(false);
  const [problem, setProblem] = useState("");
  const exportAll = async () => {
    setExporting(true);
    setProblem("");
    try {
      const every = source ? await all!(view) : found;
      const values = every.map((row) => columns.map((column) => (column.text ?? column.sort)?.(row) ?? ""));
      download(name, toCsv(columns.map((column) => column.title), values));
    } catch (error) {
      setProblem(error instanceof Error ? error.message : "The file couldn't be made.");
    }
    setExporting(false);
  };
  return (
    <div className="overflow-hidden rounded-xl border border-rule bg-sheet shadow-card">
      <div className="flex flex-wrap items-end gap-3 border-b border-rule p-3 sm:px-4">
        <label className="min-w-56 flex-1 text-sm font-semibold">
          Search
          <input type="search" value={view.words} onChange={(e) => change({ words: e.target.value })} className="mt-1 font-normal" />
        </label>
        {filters.map((filter) => (
          <label key={filter.key} className="min-w-36 flex-1 text-sm font-semibold sm:w-44 sm:flex-none">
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
      {select && chosen.length > 0 && (
        <div className="border-b border-rule bg-soft p-3">{select.bar(chosen, () => setTicked(new Set()))}</div>
      )}
      {/* relative: what is hidden for the eye must not widen the page. */}
      <div className="relative overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-soft text-mute">
            <tr>
              {select && (
                <th scope="col" className="w-10 px-3 py-2">
                  <input
                    type="checkbox"
                    aria-label="Tick all on this page"
                    className="align-middle"
                    checked={allTicked}
                    disabled={tickable.length === 0}
                    onChange={(e) => tick(tickable, e.target.checked)}
                  />
                </th>
              )}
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
                      className="group font-semibold hover:text-ink"
                    >
                      {column.title}
                      <span aria-hidden="true" className={view.key === column.key ? "text-ink" : "opacity-0 group-hover:opacity-70 group-focus-visible:opacity-70 pointer-coarse:opacity-40"}>
                        {" "}{view.key === column.key ? (view.down ? "↓" : "↑") : "↕"}
                      </span>
                    </button>
                  ) : (
                    column.title
                  )}
                </th>
              ))}
              {detail && <th scope="col" className="px-3 py-2"><span className="sr-only">Open</span></th>}
            </tr>
          </thead>
          <tbody>
            {shown.map((row) => (
              <Fragment key={id(row)}>
                <tr className="border-t border-rule transition-colors hover:bg-soft/60">
                  {select && (
                    <td className="px-3 py-2 align-top">
                      {select.can(row) && (
                        <input
                          type="checkbox"
                          aria-label={select.label(row)}
                          className="mt-0.5"
                          checked={ticked.has(id(row))}
                          onChange={(e) => tick([row], e.target.checked)}
                        />
                      )}
                    </td>
                  )}
                  {columns.map((column) => (
                    <td key={column.key} className={`px-3 py-2 align-top ${column.number ? "text-right tabular-nums" : ""} ${column.number || column.short ? "whitespace-nowrap" : ""}`}>
                      {column.main ? <div className="min-w-52">{column.show(row)}</div> : column.show(row)}
                    </td>
                  ))}
                  {detail && (
                    <td className="px-3 py-2 text-right align-top">
                      <button
                        type="button"
                        aria-expanded={open === id(row)}
                        onClick={() => setOpen(open === id(row) ? "" : id(row))}
                        className="link"
                      >
                        {open === id(row) ? "Close" : "Open"}
                      </button>
                    </td>
                  )}
                </tr>
                {detail && open === id(row) && (
                  <tr>
                    <td colSpan={span} className="bg-soft px-3 py-3">{detail(row)}</td>
                  </tr>
                )}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
      {server.error && <p role="alert" className="p-4 text-warn">{server.error.message}</p>}
      {source && !server.data && !server.error && <p role="status" className="p-4 text-mute">Reading…</p>}
      {total === 0 && (!source || server.data) && (
        <p className="p-4 text-mute">{view.words || Object.values(view.chosen).some(Boolean) || rows.length ? "Nothing matches." : empty}</p>
      )}
      <div className="flex flex-wrap items-center gap-3 border-t border-rule p-3 text-sm sm:px-4">
        <p role="status" className="text-mute">
          {total ? `${page * view.size + 1} to ${page * view.size + shown.length} of ${total}` : "0 rows"}
        </p>
        {(!source || all) && (
          <Button look="plain" className="ml-auto" disabled={exporting || total === 0} onClick={() => void exportAll()}>
            <Icon name="download" size={16} />
            {exporting ? "Exporting…" : `Export ${total ? total : ""} to a file`}
          </Button>
        )}
        {problem && <p role="alert" className="text-warn">{problem}</p>}
        {/* A list that fits on the smallest page has no pages to go through. */}
        {total > SIZES[0]! && (
          <>
            <label className={`flex items-center gap-2 ${!source || all ? "" : "ml-auto"}`}>
              Rows
              <select value={view.size} onChange={(e) => change({ size: Number(e.target.value) })} className="w-auto">
                {SIZES.map((size) => (
                  <option key={size} value={size}>{size}</option>
                ))}
              </select>
            </label>
            <div className="flex items-center gap-3">
              <Button look="plain" disabled={page === 0} onClick={() => change({ page: page - 1 })}>Previous</Button>
              <span className="tabular-nums">Page {page + 1} of {pages}</span>
              <Button look="plain" disabled={page >= pages - 1} onClick={() => change({ page: page + 1 })}>Next</Button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
