import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import type { IconName } from "./icons";
import { Menu, type Item } from "./Menu";
import { Action, Empty, Icon, Note, Waiting, type Tone } from "./parts";

export interface Column<T> {
  title: string;
  show: (row: T) => ReactNode;
  /** The name of this order. Without it, the column can't be sorted. */
  sort?: string;
  right?: boolean;
  /** Takes a whole line on a phone, for longer text. */
  whole?: boolean;
  /** Left out on a phone. */
  off?: boolean;
}

export interface Look<T> {
  /** Names the list for people who can't see it. */
  label: string;
  columns: Column<T>[];
  /** Tabs above the list. `value` is also the name of its count. */
  views?: { title: string; value: string; tone?: Tone }[];
  filters?: { title: string; name: string; options: [value: string, title: string][]; single?: boolean }[];
  find: string;
  /** Without titles above the columns, for a list of messages. */
  plain?: boolean;
  name: (row: T) => string;
  acts?: (row: T) => (Item | "-")[];
  empty: { icon?: IconName; title: string; text?: string; act?: ReactNode };
}

/** What somebody chose. */
export interface Chosen {
  search: string;
  view?: string;
  filters: Record<string, string[]>;
  sort: string;
  down: boolean;
  page: number;
  size: number;
}

/** One page of the list, with the numbers around it. */
export interface Part<T> {
  rows: T[];
  found: number;
  total: number;
  page: number;
  size: number;
  counts: Record<string, number>;
}

interface Props<T> extends Look<T> {
  chosen: Chosen;
  /** Everything but another page leads back to the first one. */
  choose: (change: Partial<Chosen>) => void;
  data?: Part<T>;
  error?: Error | null;
  busy?: boolean;
  again?: () => void;
}

export const USUAL_SIZE = 25;
const SIZES = [10, USUAL_SIZE, 50, 100];
const TYPING_MS = 250;
/** Two or three words as long as this make a list wider than the page, unless they may break. */
const LONG_WORD = /\S{41}/;

const hasLongWord = (part: Node): boolean =>
  part.hasChildNodes() ? [...part.childNodes].some(hasLongWord) : LONG_WORD.test(part.textContent ?? "");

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
 * How a list looks: views, search, filters, sorting and pages. Use DataTable when the entries
 * are on a server, and ListTable when the browser has them all.
 */
export function TableView<T extends { id: string | number }>(props: Props<T>) {
  const { label, columns, views, filters = [], find, name, acts, empty, plain } = props;
  const { chosen, choose, data, error, busy, again: reload } = props;
  const { search: wanted, view, sort: by, down, size } = chosen;
  const [typed, setTyped] = useState(wanted);
  // "Back" or a click in the menu changes the search from outside, and the field follows it.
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
      choose({ search: typed });
    }, TYPING_MS);
    return () => window.clearTimeout(timer);
  });
  const on = (filter: string) => chosen.filters[filter] ?? [];
  const narrowed = !!wanted || filters.some((filter) => on(filter.name).length > 0);
  const clear = () => {
    sent.current = "";
    setTyped("");
    choose({ search: "", filters: {} });
  };
  const flip = (filter: string, value: string, single?: boolean) => {
    const now = on(filter);
    const after = now.includes(value) ? now.filter((v) => v !== value) : single ? [value] : [...now, value];
    choose({ filters: { ...chosen.filters, [filter]: after } });
  };
  const again = (
    <Action small icon="again" onClick={reload} disabled={busy}>
      Try again
    </Action>
  );
  const last = data ? Math.max(1, Math.ceil(data.found / data.size)) : 1;
  const box = useRef<HTMLElement>(null);
  const lines = useRef<HTMLTableSectionElement>(null);
  useLayoutEffect(() => {
    for (const cell of lines.current?.querySelectorAll("td") ?? []) {
      cell.toggleAttribute("data-long", hasLongWord(cell));
    }
  });
  const turn = (page: number) => {
    choose({ page });
    // The buttons are at the end of the list, and the new page is read from its start.
    box.current?.scrollIntoView?.({ block: "start" });
  };
  return (
    <section ref={box} className="k-table" aria-label={label} aria-busy={busy}>
      {views && (
        <nav className="k-views" aria-label="Views">
          {views.map((one) => (
            <button
              key={one.value}
              type="button"
              aria-pressed={one.value === view}
              onClick={() => choose({ view: one.value })}
            >
              {one.title}
              {/* Before the list is there, nobody knows the number, and a 0 would say "none". */}
              {data && <i className={one.tone}>{(data.counts[one.value] ?? 0).toLocaleString()}</i>}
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
          const now = on(filter.name);
          const names = filter.options.filter(([value]) => now.includes(value)).map(([, title]) => title);
          return (
            <Menu
              key={filter.name}
              className={`k-filter ${now.length ? "on" : ""}`}
              items={filter.options.map(([value, title]) => ({
                title,
                on: now.includes(value),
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
      {error && data && (
        <div style={{ padding: 12 }}>
          <Note tone="bad" title="This list may be out of date." acts={again}>
            {error.message}
          </Note>
        </div>
      )}
      {!data && error && (
        <div role="alert">
          <Empty icon="warning" title="This list can't be shown right now" text={error.message}>
            {again}
          </Empty>
        </div>
      )}
      {!data && !error && (
        <div style={{ padding: 40, textAlign: "center" }}>
          <Waiting />
        </div>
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
                      onSort={(order) => choose({ sort: order, down: order === by && !down })}
                    />
                  ))}
                  {acts && (
                    <th>
                      <span className="k-hide">Actions</span>
                    </th>
                  )}
                </tr>
              </thead>
              <tbody ref={lines}>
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
                <select value={size} onChange={(event) => choose({ size: Number(event.target.value) })}>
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
