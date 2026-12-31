import { useEffect, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { createPortal } from "react-dom";
import type { IconName } from "./icons";
import { useCover } from "./Kit";
import { Action, Icon, Note } from "./parts";

export interface Found {
  title: string;
  /** What it is, such as "Laptop, given to Asha Rao". */
  text?: string;
  icon?: IconName;
  /** Its address, such as #/equipment/7. */
  to: string;
}

interface Props {
  /** Says what can be found, such as "Search people and equipment". */
  asks?: string;
  /** Gives the few that fit best, and only what this person may see. */
  find: (text: string) => Found[] | Promise<Found[]>;
}

const TYPING_MS = 250;

/** Searches everything, from any page and also with Ctrl K. It goes into the frame's `find`. */
export function Finder({ asks = "Search everything", find }: Props) {
  const [open, setOpen] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const press = (event: globalThis.KeyboardEvent) => {
      // Not over a form: whoever goes to another page from there loses what they typed.
      const covered = button.current?.closest("[inert]");
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k" && !covered) {
        event.preventDefault();
        setOpen(true);
      }
    };
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  }, []);
  return (
    <>
      <button ref={button} type="button" className="k-find" aria-haspopup="dialog" onClick={() => setOpen(true)}>
        <Icon name="search" size={17} />
        <span>{asks}</span>
        <kbd aria-hidden="true">Ctrl K</kbd>
      </button>
      {open && <Palette asks={asks} find={find} onClose={() => setOpen(false)} />}
    </>
  );
}

interface Answer {
  /** The text that this is the answer to. */
  to: string;
  found?: Found[];
  error?: string;
}

function Palette({ asks, find, onClose }: Required<Props> & { onClose: () => void }) {
  const [text, setText] = useState("");
  const [answer, setAnswer] = useState<Answer>({ to: "" });
  const [turn, setTurn] = useState(0);
  const box = useRef<HTMLDivElement>(null);
  const layer = useCover(box, "input");
  const ask = useRef(find);
  ask.current = find;
  const wanted = text.trim();
  // Asks after a short pause. A late answer to an earlier text is left out.
  useEffect(() => {
    if (!wanted) {
      return undefined;
    }
    let late = false;
    const give = (one: Omit<Answer, "to">) => !late && setAnswer({ to: wanted, ...one });
    const timer = window.setTimeout(async () => {
      try {
        give({ found: await ask.current(wanted) });
      } catch (error) {
        console.error(error);
        give({ error: error instanceof Error ? error.message : "That didn't work." });
      }
    }, TYPING_MS);
    return () => {
      late = true;
      window.clearTimeout(timer);
    };
  }, [wanted, turn]);
  if (!layer) {
    return null;
  }
  const ready = !!wanted && answer.to === wanted;
  const links = () => [...(box.current?.querySelectorAll<HTMLElement>("input, .k-menu a") ?? [])];
  const keys = (event: KeyboardEvent) => {
    if (event.key === "Escape") {
      event.stopPropagation();
      onClose();
    }
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (step) {
      event.preventDefault();
      const all = links();
      const now = all.findIndex((one) => one === document.activeElement);
      all[Math.max(0, Math.min(all.length - 1, now + step))]?.focus();
    }
    if (event.key === "Enter" && event.target instanceof HTMLInputElement && ready) {
      links()[1]?.click();
    }
  };
  return createPortal(
    <>
      <div className="k-shade" onClick={onClose} />
      <div ref={box} className="k-dialog k-palette" role="dialog" aria-modal="true" aria-label={asks} onKeyDown={keys}>
        <div className="k-search">
          <Icon name="search" size={20} />
          <input
            type="search"
            value={text}
            maxLength={200}
            onChange={(event) => setText(event.target.value)}
            placeholder={asks}
            aria-label={asks}
          />
        </div>
        <div className="k-body" style={{ padding: 6 }} aria-busy={!!wanted && !ready}>
          {ready && answer.error && (
            <Note
              tone="bad"
              acts={
                <Action
                  small
                  onClick={() => {
                    setAnswer({ to: "" });
                    setTurn(turn + 1);
                  }}
                >
                  Try again
                </Action>
              }
            >
              {answer.error}
            </Note>
          )}
          <div role="status">
            {!wanted && <Hint>Type a name, a number or a word.</Hint>}
            {wanted && !ready && <Hint>Searching…</Hint>}
            {ready && answer.found?.length === 0 && <Hint>Nothing found for “{wanted}”.</Hint>}
          </div>
          {ready && !!answer.found?.length && (
            <div className="k-menu">
              {answer.found.map((one) => (
                <a key={`${one.to} ${one.title}`} href={one.to} onClick={onClose}>
                  <Icon name={one.icon ?? "right"} />
                  <span>
                    {one.title}
                    {one.text && <small>{one.text}</small>}
                  </span>
                </a>
              ))}
            </div>
          )}
        </div>
      </div>
    </>,
    layer,
  );
}

function Hint({ children }: { children: ReactNode }) {
  return (
    <p className="k-quiet" style={{ padding: 18, textAlign: "center" }}>
      {children}
    </p>
  );
}
