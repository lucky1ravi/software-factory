import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
  type RefObject,
} from "react";
import { createPortal } from "react-dom";
import { Icon } from "./parts";
import type { IconName } from "./icons";

interface Told {
  id: number;
  text: string;
  icon: IconName;
  undo?: () => unknown;
  fault?: boolean;
}

interface More {
  icon?: IconName;
  /** For what can be taken back. The message then stays longer. */
  undo?: () => unknown;
}

interface Tools {
  layer: HTMLElement | null;
  /** Says for a moment that something worked. For what can fail, use `attempt`. */
  tell: (text: string, more?: More) => void;
  /** Does something that can fail, such as saving. What went wrong is said, and stays until it's closed. */
  attempt: (work: () => unknown) => Promise<void>;
  cover: () => () => void;
}

const Context = createContext<Tools | null>(null);

export function useKit(): Tools {
  const tools = useContext(Context);
  if (!tools) {
    throw new Error("Put <Kit> around the app.");
  }
  return tools;
}

/** A fault in the program has no words for people. */
const inWords = (error: unknown) =>
  error instanceof Error && !(error instanceof TypeError || error instanceof ReferenceError)
    ? error.message
    : "That didn't work. Try again.";

const SECONDS = { usual: 5, undo: 9 };

/** Goes once around the app. Holds what lies over the pages: dialogs, menus and messages. */
export function Kit({ children }: { children: ReactNode }) {
  const [layer, setLayer] = useState<HTMLElement | null>(null);
  const [covers, setCovers] = useState(0);
  const [told, setTold] = useState<Told[]>([]);
  const next = useRef(0);
  const timers = useRef(new Set<number>());
  useEffect(() => {
    const waiting = timers.current;
    return () => waiting.forEach((timer) => window.clearTimeout(timer));
  }, []);
  const away = useCallback((id: number) => setTold((all) => all.filter((one) => one.id !== id)), []);
  const tell = useCallback(
    (text: string, more: More = {}) => {
      const id = (next.current += 1);
      setTold((all) => [...all.slice(-2), { id, text, icon: more.icon ?? "check", undo: more.undo }]);
      const time = 1000 * (more.undo ? SECONDS.undo : SECONDS.usual);
      timers.current.add(window.setTimeout(() => away(id), time));
    },
    [away],
  );
  const attempt = useCallback(async (work: () => unknown) => {
    try {
      await work();
    } catch (error) {
      console.error(error);
      const id = (next.current += 1);
      setTold((all) => [...all.slice(-2), { id, text: inWords(error), icon: "warning", fault: true }]);
    }
  }, []);
  /** Where the keyboard was before the boxes that have just closed. */
  const back = useRef<Element[]>([]);
  const cover = useCallback(() => {
    // One box that opens as another one closes begins where that one began.
    const before = back.current.find((one) => one.isConnected) ?? document.activeElement;
    back.current = [];
    setCovers((n) => n + 1);
    return () => {
      if (before) {
        back.current.push(before);
      }
      setCovers((n) => n - 1);
    };
  }, []);
  // Not sooner: the page takes the keyboard again only after it's drawn as usable.
  useEffect(() => {
    const before = back.current.find((one) => one.isConnected);
    back.current = [];
    if (before instanceof HTMLElement) {
      before.focus();
    }
  }, [covers]);
  const tools = useMemo(() => ({ layer, tell, attempt, cover }), [layer, tell, attempt, cover]);
  return (
    <Context value={tools}>
      <div className="k-app">
        {/* While a dialog is open, nothing behind it can be used or reached with the keyboard. */}
        <div inert={covers > 0} style={{ height: "100%" }}>
          {children}
        </div>
        <div className="k-layer" ref={setLayer}>
          <div className="k-toasts" role="status">
            {told.map((one) => (
              <div key={one.id} className="k-toast" role={one.fault ? "alert" : undefined}>
                <Icon name={one.icon} color={one.fault ? "#ffb4ab" : undefined} />
                <span>{one.text}</span>
                {one.undo && (
                  <button
                    type="button"
                    onClick={() => {
                      away(one.id);
                      void attempt(() => one.undo?.());
                    }}
                  >
                    Undo
                  </button>
                )}
                {one.fault && (
                  <button type="button" onClick={() => away(one.id)}>
                    Close
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </Context>
  );
}

/** What lies over the page, the last one on top. */
const opened: symbol[] = [];

/**
 * Escape closes what is on top, wherever the keyboard is. After a click on a button that is
 * gone now or switched off, it is nowhere: then the next key starts in the box again.
 */
export function useEscape(box: RefObject<HTMLElement | null>, isOpen: boolean, onClose: () => void) {
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {
    if (!isOpen) {
      return undefined;
    }
    const me = Symbol("open");
    opened.push(me);
    const press = (event: KeyboardEvent) => {
      // While somebody writes a word in another script, Escape belongs to that.
      if (opened.at(-1) !== me || event.defaultPrevented || event.isComposing) {
        return;
      }
      // Under something that covers the whole app, such as a page to sign in.
      if (box.current?.closest("[inert]")) {
        return;
      }
      if (event.key === "Escape") {
        close.current();
      } else if (document.activeElement === document.body) {
        box.current?.focus();
      }
    };
    document.addEventListener("keydown", press);
    return () => {
      opened.splice(opened.indexOf(me), 1);
      document.removeEventListener("keydown", press);
    };
  }, [isOpen, box]);
}

/**
 * While a box lies over the page, the keyboard starts in it, and Escape closes it. Afterwards
 * the keyboard goes back to where it was. Give the box a tabIndex of -1.
 */
export function useCover(
  box: RefObject<HTMLElement | null>,
  first: string,
  onClose: () => void,
): HTMLElement | null {
  const { layer, cover } = useKit();
  useEscape(box, !!layer, onClose);
  useEffect(() => {
    // A page that starts with an open box has the layer a moment later.
    if (!layer) {
      return undefined;
    }
    const uncover = cover();
    (box.current?.querySelector<HTMLElement>(first) ?? box.current)?.focus();
    return uncover;
  }, [layer, cover, box, first]);
  return layer;
}

interface OverProps {
  title: string;
  text?: ReactNode;
  /** At the side, for a form. Otherwise in the middle, for a question. */
  panel?: boolean;
  onClose: () => void;
  children?: ReactNode;
  foot: ReactNode;
}

const FIRST_FIELD = ["input", "select", "textarea"].map((field) => `.k-body ${field}:enabled`).join();

/** Something that opens over the page. Escape closes it, and the keyboard goes back to where it was. */
export function Over({ title, text, panel, onClose, children, foot }: OverProps) {
  const box = useRef<HTMLDivElement>(null);
  const layer = useCover(box, FIRST_FIELD, onClose);
  if (!layer) {
    return null;
  }
  return createPortal(
    <>
      <div className="k-shade" onClick={onClose} />
      <div
        ref={box}
        className={panel ? "k-panel" : "k-dialog"}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        tabIndex={-1}
      >
        <header>
          <div>
            <h2>{title}</h2>
            {text && <p>{text}</p>}
          </div>
          <button type="button" className="k-round" onClick={onClose} aria-label="Close">
            <Icon name="close" />
          </button>
        </header>
        <div className="k-body">{children}</div>
        <footer>{foot}</footer>
      </div>
    </>,
    layer,
  );
}
