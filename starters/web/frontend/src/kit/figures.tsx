import {
  useLayoutEffect,
  useRef,
  useState,
  type CSSProperties,
  type KeyboardEvent,
  type PointerEvent,
  type ReactNode,
} from "react";
import type { IconName } from "./icons";
import { Icon } from "./parts";

type Show = (value: number) => string;

const plain: Show = (value) => value.toLocaleString();

interface StatProps {
  title: string;
  icon?: IconName;
  /** Leave it out while it's loading. */
  value?: string | number;
  /** Against the time before: 12 is shown as +12. */
  change?: number;
  /** Writes the change, such as "3%" or an amount of money. */
  show?: Show;
  /** Which way is good. Of complaints, it's less. */
  good?: "more" | "less";
  /** Under the number, such as "since last month". */
  text?: string;
  /** The last values, the newest at the end. */
  trend?: number[];
  wide?: 3 | 4 | 6;
  /** Beside the number, such as a link to what it counts. */
  children?: ReactNode;
}

/** A key figure. Put several in a <div className="k-grid">: on a phone, two of the smallest stand side by side. */
export function Stat(props: StatProps) {
  const { title, icon, value, change, show = plain, good = "more", text, trend, wide = 3, children } = props;
  const more = (change ?? 0) > 0;
  const tone = change ? (more === (good === "more") ? "good" : "bad") : "";
  return (
    <dl className={`k-card k-stat w${wide} ${wide === 3 ? "half" : ""}`}>
      <dt>
        {icon && <Icon name={icon} size={17} />}
        {title}
      </dt>
      <dd>
        <b className="k-num">{typeof value === "number" ? plain(value) : (value ?? "…")}</b>
        {trend && trend.length > 1 && <Spark values={trend} />}
        {children}
      </dd>
      {(change !== undefined || text) && (
        <dd className="k-delta">
          {change !== undefined && (
            <em className={tone}>
              {change !== 0 && <Icon name={more ? "arrowUp" : "arrowDown"} size={13} />}
              {change === 0 ? "±" : more ? "+" : "−"}
              {show(Math.abs(change))}
            </em>
          )}
          {text && <span>{text}</span>}
        </dd>
      )}
    </dl>
  );
}

/** A small picture of the way so far. The number beside it is what counts, so it isn't read out. */
function Spark({ values }: { values: number[] }) {
  const [wide, high] = [84, 30];
  const [least, most] = [Math.min(...values), Math.max(...values)];
  const x = (n: number) => 1 + (n / (values.length - 1)) * (wide - 6);
  const y = (value: number) => 3 + (high - 6) * (1 - (value - least) / (most - least || 1));
  const end = values.length - 1;
  return (
    <svg width={wide} height={high} viewBox={`0 0 ${wide} ${high}`} aria-hidden="true">
      <path
        d={`M${values.map((value, n) => `${x(n)} ${y(value)}`).join("L")}`}
        fill="none"
        stroke="var(--main)"
        strokeWidth="2"
        strokeLinejoin="round"
        strokeLinecap="round"
        opacity=".55"
      />
      <circle cx={x(end)} cy={y(values[end] ?? 0)} r="3.5" fill="var(--main)" stroke="#fff" strokeWidth="1.5" />
    </svg>
  );
}

interface MeterProps {
  title: string;
  value: number;
  of: number;
  /** Instead of "8 of 10", such as "8 GB of 10 GB". */
  text?: string;
}

/** How much of something is used. From 80% on it warns. */
export function Meter({ title, value, of, text }: MeterProps) {
  const share = of > 0 ? Math.min(100, Math.max(0, (value / of) * 100)) : 0;
  return (
    <div className={`k-meter ${share >= 80 ? "warn" : ""}`}>
      <div>
        <span>{title}</span>
        <b className="k-num">{text ?? `${plain(value)} of ${plain(of)}`}</b>
      </div>
      <i style={{ "--at": `${share}%` } as CSSProperties} />
    </div>
  );
}

const colour = (n: number) => ({ "--c": `var(--s${(n % 4) + 1})` }) as CSSProperties;

interface SplitProps {
  parts: { title: string; value: number; text?: string }[];
  show?: Show;
}

/** Shares of a whole, two to four parts. For more, a list says it better. */
export function Split({ parts, show = plain }: SplitProps) {
  const sum = parts.reduce((all, part) => all + part.value, 0);
  return (
    <>
      <div className="k-split" aria-hidden="true">
        {parts.map((part, n) => (
          <i key={part.title} style={{ ...colour(n), flex: `${part.value} 0 0` }} />
        ))}
      </div>
      <ul className="k-parts">
        {parts.map((part, n) => (
          <li key={part.title} style={colour(n)}>
            <span>
              {part.title}
              {part.text && <small style={{ display: "block", width: "auto", textAlign: "left" }}>{part.text}</small>}
            </span>
            <b>{show(part.value)}</b>
            <small>{sum ? Math.round((part.value / sum) * 100) : 0}%</small>
          </li>
        ))}
      </ul>
    </>
  );
}

interface Series {
  title: string;
  /** One for each label. */
  values: number[];
}

interface ChartProps {
  title: string;
  text?: ReactNode;
  /** What stands in the head beside the title, such as a switch for the time that the chart shows. */
  acts?: ReactNode;
  /** What stands below, such as the months. */
  labels: string[];
  /** Up to four lines, each in its own colour. Bars have one. */
  series: Series[];
  kind?: "line" | "bars";
  /** Only the last bar in full colour, such as the month that is running. */
  last?: boolean;
  show?: Show;
  /** A shorter form for the side, such as "12k". */
  short?: Show;
  /** What the labels are. It heads the first column when the chart is shown as a table. */
  along?: string;
  /** What to say when there is nothing to draw. */
  none?: string;
  height?: number;
  /** Twelfths of the page's width on a computer. On a phone it's always the whole. */
  wide?: 4 | 5 | 6 | 7 | 8 | 9;
}

/** A chart in a box. A button shows the same numbers as a table, for everyone who can't read a drawing. */
export function Chart(props: ChartProps) {
  const { title, text, acts, labels, series, along = "When", none = "Nothing in this time", height = 230, wide } = props;
  const [flat, setFlat] = useState(false);
  const nothing = !labels.length || series.every(({ values }) => values.every((value) => !value));
  return (
    <section className={`k-card ${wide ? `w${wide}` : ""}`} aria-label={title}>
      <header>
        <div>
          <h2>{title}</h2>
          {text && <p>{text}</p>}
        </div>
        {acts}
        {!nothing && (
          <button
            type="button"
            className="k-round"
            aria-pressed={flat}
            aria-label={`Show as a table: ${title}`}
            title="Show as a table"
            onClick={() => setFlat(!flat)}
          >
            <Icon name={flat ? "chart" : "table"} size={18} />
          </button>
        )}
      </header>
      <div className="k-in">
        {nothing ? (
          <div className="k-none" style={{ height }}>
            {none}
          </div>
        ) : flat ? (
          <Numbers {...props} along={along} height={height} />
        ) : (
          <>
            {series.length > 1 && (
              <div className="k-legend" style={{ marginBottom: 10 }}>
                {series.map((one, n) => (
                  <span key={one.title} style={colour(n)}>
                    {one.title}
                  </span>
                ))}
              </div>
            )}
            <Drawing {...props} height={height} />
          </>
        )}
      </div>
    </section>
  );
}

function Numbers({ title, labels, series, show = plain, along, height }: ChartProps) {
  return (
    <div style={{ maxHeight: height, overflow: "auto" }} role="region" aria-label={`${title}, as a table`} tabIndex={0}>
      <table className="k-plain">
        <thead>
          <tr>
            <th scope="col">{along}</th>
            {series.map((one) => (
              <th key={one.title} scope="col">
                {one.title}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {labels.map((label, n) => (
            <tr key={n}>
              <th scope="row">{label}</th>
              {series.map((one) => (
                <td key={one.title}>{show(one.values[n] ?? 0)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** Round steps from the least to the most: 0, 5, 10 and never 0, 4.3, 8.6. The 0 is always one of them. */
export function steps(least: number, most: number): number[] {
  const [low, high] = [Math.min(0, least), Math.max(0, most)];
  const raw = Math.max(high - low, 1) / 4;
  const power = 10 ** Math.floor(Math.log10(raw));
  const round = [1, 2, ...(power < 10 ? [] : [2.5]), 5, 10].map((times) => times * power);
  // Few things are counted one by one: there is no half a person.
  const step = Math.max(round.find((one) => one >= raw - 1e-9) ?? raw, high - low < 8 ? 1 : 0);
  const first = Math.floor(low / step + 1e-9);
  const last = Math.max(first + 1, Math.ceil(high / step - 1e-9));
  return Array.from({ length: last - first + 1 }, (_, n) => (first + n) * step);
}

/** How wide a box is, also after the window or the menu changed. */
function useWidth() {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(0);
  useLayoutEffect(() => {
    const measure = () => setWidth(box.current?.clientWidth || 600);
    measure();
    if (!box.current || typeof ResizeObserver === "undefined") {
      return undefined;
    }
    const watch = new ResizeObserver(measure);
    watch.observe(box.current);
    return () => watch.disconnect();
  }, []);
  return [box, width] as const;
}

const TOP = 10;
const UNDER = 24;
const LETTER = 6.6;
const LABEL = 74;

function Drawing({ title, labels, series, kind, last, show = plain, short = show, height = 230 }: ChartProps) {
  const [box, width] = useWidth();
  const [spot, setSpot] = useState<number | null>(null);
  const bars = kind === "bars";
  const drawn = bars ? series.slice(0, 1) : series;
  const values = drawn.flatMap((one) => one.values);
  const marks = steps(Math.min(...values), Math.max(...values));
  const [low, high] = [marks[0] ?? 0, marks.at(-1) ?? 1];
  const left = Math.max(...marks.map((mark) => short(mark).length)) * LETTER + 12;
  const floor = height - UNDER;
  const end = labels.length - 1;
  const slot = (width - left - 8) / (bars ? labels.length : end || 1);
  const x = (n: number) => left + slot * (bars ? n + 0.5 : n);
  const y = (value: number) => TOP + (floor - TOP) * (1 - (value - low) / (high - low));
  // As many labels as fit beside each other, counted from the newest.
  const every = Math.ceil(labels.length / Math.max(2, Math.floor((width - left) / LABEL)));
  const tint = (n: number) => (drawn.length === 1 ? "var(--main)" : `var(--s${(n % 4) + 1})`);
  const at = (n: number) => Math.max(0, Math.min(end, n));
  const point = (event: PointerEvent<SVGSVGElement>) => {
    const along = (event.clientX - event.currentTarget.getBoundingClientRect().left - left) / slot;
    setSpot(at(bars ? Math.floor(along) : Math.round(along)));
  };
  const keys = (event: KeyboardEvent) => {
    const now = spot ?? end;
    const next = { ArrowLeft: now - 1, ArrowRight: now + 1, Home: 0, End: end }[event.key];
    if (next !== undefined) {
      event.preventDefault();
      setSpot(at(next));
    }
  };
  // The bar that is pointed at stands out, and otherwise the last one, if it's asked for.
  const bright = spot ?? (last ? end : null);
  const newest = drawn.map((one) => `${one.title} ${show(one.values[end] ?? 0)}`).join(", ");
  return (
    <div ref={box} className="k-chart" style={{ height }}>
      {width > 0 && (
        <svg
          viewBox={`0 0 ${width} ${height}`}
          height={height}
          role="img"
          aria-label={`${title}. ${labels[end]}: ${newest}`}
          tabIndex={0}
          onPointerMove={point}
          onPointerDown={point}
          // A finger leaves at once. What it pointed at stays until something else is touched.
          onPointerLeave={(event) => event.pointerType === "mouse" && setSpot(null)}
          onFocus={() => setSpot((now) => now ?? end)}
          onBlur={() => setSpot(null)}
          onKeyDown={keys}
        >
          {marks.map((mark) => (
            <g key={mark}>
              <line className={mark ? "grid" : "base"} x1={left} x2={width - 4} y1={y(mark)} y2={y(mark)} />
              <text x={left - 9} y={y(mark) + 4} textAnchor="end">
                {short(mark)}
              </text>
            </g>
          ))}
          {labels.map(
            (label, n) =>
              (end - n) % every === 0 && (
                <text key={n} x={x(n)} y={height - 5} textAnchor={!bars && n === end ? "end" : "middle"}>
                  {label}
                </text>
              ),
          )}
          {bars
            ? drawn[0]?.values.map((value, n) => (
                <Bar key={n} x={x(n)} from={y(0)} to={y(value)} slot={slot} faint={bright !== null && n !== bright} />
              ))
            : drawn.map((one, n) => {
                const line = one.values.map((value, i) => `${x(i)} ${y(value)}`).join("L");
                return (
                  <g key={one.title}>
                    {drawn.length === 1 && (
                      <path d={`M${line}L${x(end)} ${y(0)}L${x(0)} ${y(0)}z`} fill={tint(n)} opacity=".1" />
                    )}
                    <path
                      d={`M${line}`}
                      fill="none"
                      stroke={tint(n)}
                      strokeWidth="2"
                      strokeLinejoin="round"
                      strokeLinecap="round"
                    />
                    <Dot x={x(end)} y={y(one.values[end] ?? 0)} colour={tint(n)} size={4.5} />
                  </g>
                );
              })}
          {spot !== null && !bars && (
            <>
              <line className="cross" x1={x(spot)} x2={x(spot)} y1="8" y2={floor} />
              {drawn.map((one, n) => (
                <Dot key={one.title} x={x(spot)} y={y(one.values[spot] ?? 0)} colour={tint(n)} size={5} />
              ))}
            </>
          )}
        </svg>
      )}
      <div role="status">
        {spot !== null && (
          <div
            className="k-tip"
            style={{
              ...(x(spot) > width / 2 ? { right: width - x(spot) + 12 } : { left: x(spot) + 12 }),
              top: Math.max(0, y(Math.max(...drawn.map((one) => one.values[spot] ?? 0))) - 54),
            }}
          >
            <small>{labels[spot]}</small>
            {drawn.map((one) => (
              <b key={one.title}>
                {show(one.values[spot] ?? 0)} {drawn.length > 1 && <small>{one.title}</small>}
              </b>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function Dot({ x, y, colour: fill, size }: { x: number; y: number; colour: string; size: number }) {
  return <circle cx={x} cy={y} r={size} fill={fill} stroke="#fff" strokeWidth="2" />;
}

/** One bar with round corners at its far end. Below 0 it hangs down. */
function Bar({ x, from, to, slot, faint }: { x: number; from: number; to: number; slot: number; faint?: boolean }) {
  const long = from - to;
  if (!long) {
    return null;
  }
  const wide = Math.min(26, slot * 0.62);
  const bend = Math.min(4, wide / 2, Math.abs(long));
  const way = Math.sign(long);
  return (
    <path
      className="bar"
      d={
        `M${x - wide / 2} ${from}V${to + way * bend}q0 ${-way * bend} ${bend} ${-way * bend}` +
        `h${wide - 2 * bend}q${bend} 0 ${bend} ${way * bend}V${from}z`
      }
      fill="var(--main)"
      opacity={faint ? 0.45 : undefined}
    />
  );
}
