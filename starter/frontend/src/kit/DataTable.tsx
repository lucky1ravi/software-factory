import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { useSearchParams } from "react-router-dom";
import { get } from "../api/client";
import type { PageOf } from "../api/types";
import type { IconName } from "./icons";
import { Menu, type Item } from "./Menu";
import { Action, Empty, Icon, Note, type Tone } from "./parts";

export interface Column<T> {
  title: string;
  show: (row: T) => ReactNode;
  /** What the server calls this order. Without it, the column can't be sorted. */
  sort?: string;
  right?: boolean;
  /** Takes a whole line on a phone, for longer text. */
  whole?: boolean;
  /** Left out on a phone. */
  off?: boolean;
}

interface Props<T> {
  /** Names the list for people, and for the queries that a change has to load again. */
  label: string;
  queryKey: string;
  /** Answers with one page, see PageOf on the server. */
  path: string;
  columns: Column<T>[];
  /** Tabs above the list. `value` is what the server gets, and the name of its count. */
  views?: { title: string; value: string; tone?: Tone }[];
  filters?: { title: string; name: string; options: [value: string, title: string][]; single?: boolean }[];
  find: string;
  /** Without titles above the columns, for a list of messages. */
  plain?: boolean;
  sort: { by: string; down?: boolean };
  name: (row: T) => string;
  acts?: (row: T) => (Item | "-")[];
  empty: { icon?: IconName; title: string; text?: string; act?: ReactNode };
}

const SIZES = [10, 25, 50, 100];
const USUAL = 25;
const TYPING_MS = 250;

/** The pages to offer: the first, the last, and those around this one. */
export function around(page: number, last: number): number[] {
  if (last <= 7) {
    return Array.from({ length: last }, (_, n) => n + 1);
  }
  const near = [1, 2, page - 1, page, page + 1, last - 1, last];
  return [...new Set(near)]
    .filter((n) => n >= 1 && n <= last)
    .filter((n) => n === 1 || n === last || Math.abs(n - page) <= 1)
    .sort((a, b) => a - b);
}

/**
 * A list that also holds with thousands of entries. The server searches, filters, sorts and
 * cuts it into pages. What somebody chose stands in the address, so that "Back", a reload and
 * a link that is sent to somebody else lead to the same list.
 */
export function DataTable<T extends { id: string | number }>(props: Props<T>) {
  const { label, queryKey, path, columns, views, filters = [], find, sort, name, acts, empty, plain } = props;
  const [chosen, choose] = useSearchParams();
  const wanted = chosen.get("search") ?? "";
  const [typed, setTyped] = useState(wanted);
  const change = (edit: (next: URLSearchParams) => void, keepPage = false) =>
    choose(
      (before) => {
        const next = new URLSearchParams(before);
        edit(next);
        if (!keepPage) {
          next.delete("page");
        }
        return next;
      },
      { replace: true },
    );
  // "Back" or a click in the menu changes the address, and the field follows it.
  const sent = useRef(wanted);
  useEffect(() => {
    if (wanted !== sent.current) {
      sent.current = wanted;
      setTyped(wanted);
    }
  }, [wanted]);
  // Asks only after a short pause, not at every letter.
  useEffect(() => {
    if (typed === wanted) {
      return undefined;
    }
    const timer = window.setTimeout(() => {
      sent.current = typed;
      change((next) => (typed ? next.set("search", typed) : next.delete("search")));
    }, TYPING_MS);
    return () => window.clearTimeout(timer);
  });
  const by = chosen.get("sort") ?? sort.by;
  const down = chosen.has("down") ? chosen.get("down") === "true" : !!sort.down;
  const view = chosen.get("view") ?? views?.[0]?.value;
  const size = Number(chosen.get("size")) || USUAL;
  const asked = new URLSearchParams(chosen);
  asked.set("sort", by);
  asked.set("down", String(down));
  asked.set("size", String(size));
  if (view) {
    asked.set("view", view);
  }
  const list = useQuery({
    queryKey: [queryKey, asked.toString()],
    queryFn: () => get<PageOf<T>>(`${path}?${asked}`),
    placeholderData: keepPreviousData,
  });
  // A page that fails to load leaves the one before it on the screen, with a note.
  const [seen, setSeen] = useState(list.data);
  if (list.data && list.data !== seen) {
    setSeen(list.data);
  }
  const data = list.data ?? seen;
  const narrowed = !!wanted || filters.some((filter) => chosen.has(filter.name));
  const clear = () => {
    setTyped("");
    change((next) => ["search", ...filters.map((f) => f.name)].forEach((n) => next.delete(n)));
  };
  const flip = (filter: string, value: string, single?: boolean) =>
    change((next) => {
      const now = next.getAll(filter);
      next.delete(filter);
      const after = now.includes(value) ? now.filter((v) => v !== value) : single ? [value] : [...now, value];
      after.forEach((v) => next.append(filter, v));
    });
  const again = (
    <Action small icon="again" onClick={() => void list.refetch()} disabled={list.isFetching}>
      Try again
    </Action>
  );
  const last = data ? Math.max(1, Math.ceil(data.found / data.size)) : 1;
  const box = useRef<HTMLElement>(null);
  const turn = (page: number) => {
    change((next) => next.set("page", String(page)), true);
    // The buttons are at the end of the list, and the new page is read from its start.
    box.current?.scrollIntoView?.({ block: "start" });
  };
  return (
    <section ref={box} className="k-table" aria-label={label} aria-busy={list.isFetching}>
      {views && (
        <nav className="k-views" aria-label="Views">
          {views.map((one) => (
            <button
              key={one.value}
              type="button"
              aria-pressed={one.value === view}
              onClick={() => change((next) => next.set("view", one.value))}
            >
              {one.title}
              <i className={one.tone}>{(data?.counts[one.value] ?? 0).toLocaleString()}</i>
            </button>
          ))}
        </nav>
      )}
      <div className="k-tools">
        <div className="k-search">
          <Icon name="search" size={18} />
          <input
            type="search"
            value={typed}
            maxLength={200}
            onChange={(event) => setTyped(event.target.value)}
            placeholder={find}
            aria-label={find}
          />
        </div>
        {filters.map((filter) => {
          const on = chosen.getAll(filter.name);
          const names = filter.options.filter(([value]) => on.includes(value)).map(([, title]) => title);
          return (
            <Menu
              key={filter.name}
              className={`k-filter ${on.length ? "on" : ""}`}
              items={filter.options.map(([value, title]) => ({
                title,
                on: on.includes(value),
                act: () => flip(filter.name, value, filter.single),
              }))}
            >
              <Icon name="plus" size={15} />
              {filter.title}
              {names.length > 0 && <b>: {names.join(", ")}</b>}
            </Menu>
          );
        })}
        {narrowed && (
          <Action small look="quiet" onClick={clear}>
            Clear all
          </Action>
        )}
      </div>
      {list.error && data && (
        <div style={{ padding: 12 }}>
          <Note tone="bad" title="This list may be out of date." acts={again}>
            {list.error.message}
          </Note>
        </div>
      )}
      {!data && list.error && (
        <div role="alert">
          <Empty icon="warning" title="This list can't be shown right now" text={list.error.message}>
            {again}
          </Empty>
        </div>
      )}
      {!data && !list.error && (
        <p role="status" className="k-quiet" style={{ padding: 40, textAlign: "center" }}>
          Loading…
        </p>
      )}
      {data && data.rows.length === 0 && (narrowed || data.total > 0) && (
        <Empty icon="search" title="Nothing found" text="No entry fits this search and these filters.">
          {narrowed && <Action onClick={clear}>Clear search and filters</Action>}
        </Empty>
      )}
      {data && data.total === 0 && !narrowed && (
        <Empty icon={empty.icon} title={empty.title} text={empty.text}>
          {empty.act}
        </Empty>
      )}
      {data && data.rows.length > 0 && (
        <>
          <div className="k-wide">
            <table>
              <thead className={plain ? "k-hide" : ""}>
                <tr>
                  {columns.map((column) => (
                    <Title
                      key={column.title}
                      column={column}
                      now={column.sort === by ? (down ? "descending" : "ascending") : undefined}
                      onSort={(order) =>
                        change((next) => {
                          next.set("sort", order);
                          next.set("down", String(order === by && !down));
                        })
                      }
                    />
                  ))}
                  {acts && (
                    <th>
                      <span className="k-hide">Actions</span>
                    </th>
                  )}
                </tr>
              </thead>
              <tbody>
                {data.rows.map((row) => {
                  const items = acts?.(row) ?? [];
                  return (
                    <tr key={row.id}>
                      {columns.map((column, n) => (
                        <td
                          key={column.title}
                          className={`${n ? "" : "first"} ${column.right ? "right k-num" : ""} ${column.off ? "off" : ""} ${column.whole ? "whole" : ""}`}
                          data-title={column.title}
                        >
                          {column.show(row)}
                        </td>
                      ))}
                      {acts && (
                        <td className="act">
                          {items.length > 0 && (
                            <Menu label={`More for ${name(row)}`} items={items}>
                              <Icon name="more" />
                            </Menu>
                          )}
                        </td>
                      )}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <div className={`k-pages ${last > 1 ? "stays" : ""}`}>
            <div>
              <span role="status">
                <b className="k-num">
                  {((data.page - 1) * data.size + 1).toLocaleString()}–
                  {((data.page - 1) * data.size + data.rows.length).toLocaleString()}
                </b>{" "}
                of <b className="k-num">{data.found.toLocaleString()}</b>
              </span>
              <label>
                Rows{" "}
                <select value={size} onChange={(event) => change((next) => next.set("size", event.target.value))}>
                  {SIZES.map((n) => (
                    <option key={n}>{n}</option>
                  ))}
                </select>
              </label>
            </div>
            {last > 1 && <Pages page={data.page} last={last} onTurn={turn} />}
          </div>
        </>
      )}
    </section>
  );
}

interface TitleProps<T> {
  column: Column<T>;
  now?: "ascending" | "descending";
  onSort: (order: string) => void;
}

function Title<T>({ column, now, onSort }: TitleProps<T>) {
  const { sort, title } = column;
  return (
    <th scope="col" className={column.right ? "right" : ""} aria-sort={now}>
      {sort ? (
        <button type="button" onClick={() => onSort(sort)}>
          {title}
          <Icon name={now === "ascending" ? "arrowUp" : "arrowDown"} size={13} />
        </button>
      ) : (
        <span>{title}</span>
      )}
    </th>
  );
}

function Pages({ page, last, onTurn }: { page: number; last: number; onTurn: (page: number) => void }) {
  const shown = around(page, last);
  return (
    <nav aria-label="Pages">
      <button type="button" aria-label="Previous page" disabled={page === 1} onClick={() => onTurn(page - 1)}>
        <Icon name="left" size={17} />
      </button>
      {shown.map((n, i) => (
        <span key={n} style={{ display: "contents" }}>
          {n - (shown[i - 1] ?? n - 1) > 1 && <span>…</span>}
          <button
            type="button"
            aria-label={`Page ${n}`}
            aria-current={n === page ? "page" : undefined}
            onClick={() => onTurn(n)}
          >
            {n}
          </button>
        </span>
      ))}
      <button type="button" aria-label="Next page" disabled={page === last} onClick={() => onTurn(page + 1)}>
        <Icon name="right" size={17} />
      </button>
    </nav>
  );
}
