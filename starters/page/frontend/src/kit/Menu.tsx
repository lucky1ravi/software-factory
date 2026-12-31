import { useEffect, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { createPortal } from "react-dom";
import type { IconName } from "./icons";
import { useEscape, useKit } from "./Kit";
import { Icon } from "./parts";

export interface Item {
  title: string;
  icon?: IconName;
  danger?: boolean;
  /** For a choice that is on or off. The menu then stays open. */
  on?: boolean;
  /** If it throws or its promise fails, the person is told. */
  act: () => unknown;
}

interface Props {
  label?: string;
  className?: string;
  children: ReactNode;
  head?: ReactNode;
  items: (Item | "-")[];
  /** A panel instead of a list of actions, such as the notifications. The arrow keys go through its buttons and links. */
  body?: (close: () => void) => ReactNode;
  look?: string;
  onOpen?: () => void;
}

const MARGIN = 6;
const NEEDS = 300;
const CHOICES = "button, a";

/** A button that opens a list of actions or choices. The arrow keys go through it. */
export function Menu({ label, className = "k-round", children, head, items, body, look = "", onOpen }: Props) {
  const { layer, attempt } = useKit();
  const [place, setPlace] = useState<Record<string, number> | null>(null);
  const button = useRef<HTMLButtonElement>(null);
  const list = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (place) {
      list.current?.querySelector<HTMLElement>(CHOICES)?.focus();
    }
  }, [place]);
  const open = () => {
    if (place || !button.current || !layer) {
      setPlace(null);
      return;
    }
    onOpen?.();
    const own = button.current.getBoundingClientRect();
    const all = layer.getBoundingClientRect();
    const under = all.bottom - own.bottom;
    setPlace({
      ...(own.left - all.left > all.width / 2
        ? { right: Math.max(MARGIN, all.right - own.right) }
        : { left: Math.max(MARGIN, own.left - all.left) }),
      ...(under < NEEDS && own.top - all.top > under
        ? { bottom: all.bottom - own.top + MARGIN }
        : { top: own.bottom - all.top + MARGIN }),
    });
  };
  const close = () => {
    setPlace(null);
    button.current?.focus();
  };
  useEscape(list, !!place, close);
  const keys = (event: KeyboardEvent) => {
    if (event.key === "Tab") {
      event.preventDefault();
      close();
    }
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (step) {
      event.preventDefault();
      const all = [...(list.current?.querySelectorAll<HTMLElement>(CHOICES) ?? [])];
      const now = all.findIndex((one) => one === document.activeElement);
      all[(now + step + all.length) % all.length]?.focus();
    }
  };
  return (
    <>
      <button
        ref={button}
        type="button"
        className={className}
        onClick={open}
        aria-haspopup={body ? "dialog" : "menu"}
        aria-expanded={!!place}
        aria-label={label}
      >
        {children}
      </button>
      {place &&
        layer &&
        createPortal(
          <>
            <div style={{ position: "absolute", inset: 0 }} onClick={close} />
            <div
              ref={list}
              className={`k-menu ${look}`}
              role={body ? "dialog" : "menu"}
              aria-label={label}
              tabIndex={-1}
              style={place}
              onKeyDown={keys}
            >
              {head}
              {body?.(close)}
              {items.map((item, n) =>
                item === "-" ? (
                  <hr key={n} />
                ) : (
                  <button
                    key={item.title}
                    type="button"
                    role={item.on === undefined ? "menuitem" : "menuitemcheckbox"}
                    aria-checked={item.on}
                    className={item.danger ? "danger" : ""}
                    onClick={() => {
                      if (item.on === undefined) {
                        close();
                      }
                      void attempt(item.act);
                    }}
                  >
                    {item.on !== undefined ? (
                      <span style={{ width: 19, color: "var(--main)" }}>{item.on && <Icon name="check" />}</span>
                    ) : (
                      item.icon && <Icon name={item.icon} />
                    )}
                    {item.title}
                  </button>
                ),
              )}
            </div>
          </>,
          layer,
        )}
    </>
  );
}
