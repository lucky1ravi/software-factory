import { useEffect, useRef, useState, type KeyboardEvent, type ReactNode } from "react";

import Button, { BUTTON, LOOKS } from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import Icon from "../../components/Icon";
import Sheet from "../../components/Sheet";
import { write } from "./Choices";

/** One place on the way, as the list beside it names it. */
export interface Stop {
  label: string;
  href: string;
  /** open: nobody was there yet. done: seen, and fine. changed: something is different because of this person. */
  state: "open" | "done" | "changed";
  /** How many there are, for a stop with several. */
  count?: number;
}

interface Props {
  /** What the list is called. */
  label: string;
  /** What this is about, over the list. */
  head: ReactNode;
  stops: Stop[];
  /** The names in the list are whole sentences, so it gets more room. */
  wide?: boolean;
  now: number;
  /** Which one of several this is, in words. */
  where: string;
  /** What helps with this step, at its top. */
  tools?: ReactNode;
  /** What stands beside the step, such as a phone. */
  beside?: ReactNode;
  /** The words of the button that goes on. */
  next?: string;
  /** Going on leaves something open, so its button is a quiet one. */
  later?: boolean;
  /** At the end of the way, what stands in the place of that button. */
  action?: ReactNode;
  error?: Error | null;
  /** How many things can be chosen here. The number keys choose them too. */
  choices?: number;
  onChoose?: (at: number) => void;
  children: ReactNode;
}

const MARKS = {
  here: "border-primary bg-sheet",
  open: "border-edge/70 bg-sheet",
  done: "border-ok bg-ok text-sheet",
  changed: "border-primary bg-primary text-primaryink",
};

const SAID = { here: "", open: "", done: ", seen", changed: ", changed" };

/** Somebody writes there, so the keys belong to the field. */
const isField = (target: EventTarget) => (target as HTMLElement).matches("textarea, select, input:not([type=radio], [type=checkbox])");

function Stops({ label, stops, now, onGo }: Pick<Props, "label" | "stops" | "now"> & { onGo?: () => void }) {
  const list = useRef<HTMLOListElement>(null);
  // In a long list, the place where a person is stays in sight. The page itself doesn't move.
  useEffect(() => {
    const box = list.current;
    const here = box?.querySelector<HTMLElement>("[aria-current]");
    if (box && here) box.scrollTop = here.offsetTop - box.clientHeight / 2;
  }, [now]);
  return (
    <nav aria-label={label} className="flex min-h-0 flex-1 flex-col">
      <ol ref={list} className="relative min-h-0 flex-1 space-y-0.5 overflow-y-auto p-2 [scrollbar-width:thin]">
        {stops.map((stop, at) => {
          const mark = at === now ? "here" : stop.state;
          return (
            <li key={stop.href}>
              <a
                href={stop.href}
                onClick={onGo}
                aria-current={at === now ? "step" : undefined}
                className="group flex min-h-9 items-center gap-2.5 rounded-lg px-2 py-1.5 text-sm leading-snug transition-colors hover:bg-soft aria-[current=step]:bg-chosen aria-[current=step]:font-semibold aria-[current=step]:text-primary pointer-coarse:min-h-11"
              >
                <span aria-hidden="true" className={`grid size-[1.125rem] shrink-0 place-items-center rounded-full border-[1.5px] transition-colors duration-300 ${MARKS[mark]}`}>
                  {mark === "here" && <span className="size-2 rounded-full bg-primary" />}
                  {mark === "done" && <Icon name="check" size={11} />}
                  {mark === "changed" && <Icon name="edit" size={11} />}
                </span>
                <span className="line-clamp-2 min-w-0 flex-1">
                  {stop.label}
                  <span className="sr-only">{SAID[mark]}</span>
                </span>
                {stop.count !== undefined && <span className="shrink-0 text-mute tabular-nums">{stop.count}</span>}
              </a>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}

/**
 * The way through several things, one at a time. The list shows where you are and leads
 * anywhere. What is asked stands in the middle, and the way on is always in the same place.
 */
export default function Flow(props: Props) {
  const { label, head, stops, wide = false, now, where, tools, beside, next = "Next", later, action, error, choices = 0, onChoose, children } = props;
  const [listed, setListed] = useState(false);
  const [writing, setWriting] = useState(false);
  const before = useRef(now);
  const way = now < before.current ? "step-back" : "step-on";
  useEffect(() => {
    before.current = now;
  }, [now]);
  const last = stops.length - 1;
  const go = (to: number) => {
    window.location.hash = stops[to]!.href;
  };
  // They work while the focus is in the step, so they don't get in the way of other
  // tools, and never while somebody writes.
  const press = (event: KeyboardEvent) => {
    // In some languages, several keys make one letter. Enter ends it then, and nothing else.
    if (event.nativeEvent.isComposing) return;
    const held = event.ctrlKey || event.metaKey;
    const taken = isField(event.target) || (event.target as HTMLElement).matches("a, button, summary");
    if (event.key === "Enter" && now < last && (held || !taken)) {
      event.preventDefault();
      return go(now + 1);
    }
    const number = Number(event.key);
    if (held || event.altKey || isField(event.target)) return;
    if (!(number >= 1 && number <= choices)) return;
    event.preventDefault();
    const choose = () => onChoose?.(number - 1);
    // The last one is always their own words, so the keyboard goes into the field.
    if (number === choices) write(choose);
    else choose();
  };
  // Beside a phone there is less room, so the list goes away earlier.
  const [docked, folded] = beside ? ["@min-[70rem]/main:flex", "@min-[70rem]/main:hidden"] : ["@4xl/main:flex", "@4xl/main:hidden"];
  return (
    <div className="flex items-start gap-5 sm:px-5 sm:pt-5 lg:px-6 print:block print:p-0">
      <aside
        className={`sticky top-[calc(var(--bar)+var(--tabs)+1.25rem)] hidden h-[calc(100dvh-var(--bar)-var(--tabs)-1.25rem)] shrink-0 flex-col rounded-t-2xl border border-b-0 border-rule bg-sheet shadow-card print:hidden ${wide ? "w-[clamp(16rem,24cqw,27rem)]" : "w-[clamp(15rem,19cqw,20rem)]"} ${docked}`}
      >
        {head && <div className="border-b border-rule px-4 py-3">{head}</div>}
        <Stops label={label} stops={stops} now={now} />
      </aside>
      <section
        tabIndex={-1}
        onKeyDown={press}
        onFocus={(event) => setWriting(isField(event.target))}
        onBlur={() => setWriting(false)}
        className="@container/step flex min-h-[calc(100dvh-var(--bar)-var(--tabs))] min-w-0 flex-1 flex-col bg-sheet focus:outline-none sm:min-h-[calc(100dvh-var(--bar)-var(--tabs)-1.25rem)] sm:overflow-clip sm:rounded-t-2xl sm:border sm:border-b-0 sm:border-rule sm:shadow-card print:block print:min-h-0 print:overflow-visible print:border-0 print:shadow-none"
      >
        <div aria-hidden="true" className="h-1 shrink-0 bg-soft print:hidden">
          <div className="h-full rounded-r-full bg-primary transition-[width] duration-500 ease-settle" style={{ width: `${((now + 1) / stops.length) * 100}%` }} />
        </div>
        <div className="flex min-h-12 items-center justify-between gap-3 px-3 pt-1.5 sm:px-6 print:hidden">
          <p className={`hidden px-2 text-sm font-semibold text-mute ${docked}`}>{where}</p>
          {/* Where the list has no room, the same words open it. */}
          <button type="button" onClick={() => setListed(true)} className={`flex min-h-9 min-w-0 items-center gap-1 rounded-lg px-2 text-sm font-semibold text-mute hover:bg-soft hover:text-ink pointer-coarse:min-h-11 ${folded}`}>
            <span className="truncate">{where}</span>
            <Icon name="down" size={16} />
          </button>
          {tools}
        </div>
        <div className="flex-1 overflow-x-clip px-5 pt-2 pb-6 sm:px-8 print:overflow-visible print:p-0">
          <div key={now} className={way}>{children}</div>
        </div>
        <footer className="sticky bottom-0 z-[5] space-y-2.5 border-t border-rule bg-sheet px-4 py-3 sm:px-6 print:hidden">
          <ErrorNote error={error ?? null} />
          <div className="flex items-center gap-2">
            {now > 0 && (
              <Button look="plain" onClick={() => go(now - 1)} aria-label="Back">
                <Icon name="back" size={18} />
                <span className="hidden sm:inline">Back</span>
              </Button>
            )}
            {now < last - 1 && <a href={stops[last]!.href} className={`${BUTTON} ${LOOKS.quiet} whitespace-nowrap`}>Skip to the end</a>}
            <span className="ml-auto" />
            {now < last && (
              <>
                <span aria-hidden="true" className="mr-2 hidden items-center gap-1.5 text-sm whitespace-nowrap text-mute @min-[36rem]/step:pointer-fine:flex">or press {writing && <kbd>Ctrl</kbd>}<kbd>Enter</kbd></span>
                <Button look={later ? "plain" : "main"} className="whitespace-nowrap" onClick={() => go(now + 1)}>
                  {next}
                  <Icon name="forward" size={18} />
                </Button>
              </>
            )}
            {action}
          </div>
        </footer>
      </section>
      {beside}
      {listed && (
        <Sheet title={label} onClose={() => setListed(false)}>
          <Stops label={label} stops={stops} now={now} onGo={() => setListed(false)} />
        </Sheet>
      )}
    </div>
  );
}
