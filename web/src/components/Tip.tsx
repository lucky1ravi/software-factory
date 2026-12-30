import { useState, type FocusEvent, type PointerEvent, type ReactNode } from "react";
import { createPortal } from "react-dom";

interface Props {
  words: string;
  /** Beside it, for a list that stands upright. Otherwise under it. */
  beside?: boolean;
  /** Not now, for example because the words stand there already. */
  off?: boolean;
  children: ReactNode;
}

/** The name of something that shows only a picture, while the pointer or the keyboard is on it. */
export default function Tip({ words, beside = false, off = false, children }: Props) {
  const [place, setPlace] = useState<{ left: number; top: number; above?: boolean } | null>(null);
  const show = (event: PointerEvent<HTMLElement> | FocusEvent<HTMLElement>) => {
    const box = event.currentTarget.firstElementChild?.getBoundingClientRect();
    if (!box) return;
    if (beside) return setPlace({ left: box.right + 10, top: box.top + box.height / 2 });
    // At the edge of the window they move, so that all of them can be read.
    const half = words.length * 3.8 + 14;
    const left = Math.max(half, Math.min(box.left + box.width / 2, window.innerWidth - half));
    const above = box.bottom + 40 > window.innerHeight;
    setPlace({ left, top: above ? box.top - 8 : box.bottom + 8, above });
  };
  const hide = () => setPlace(null);
  return (
    <span
      className="contents"
      // A finger has no pointer that rests somewhere.
      onPointerEnter={(event) => event.pointerType === "mouse" && show(event)}
      onPointerLeave={hide}
      onPointerDown={hide}
      onFocus={(event) => event.target.matches(":focus-visible") && show(event)}
      onBlur={hide}
    >
      {children}
      {place && !off &&
        createPortal(
          <span
            aria-hidden="true"
            style={{ left: place.left, top: place.top }}
            className={`rise pointer-events-none fixed z-50 rounded-md bg-ink px-2 py-1 text-[0.8125rem] font-medium whitespace-nowrap text-ground shadow-lift ${beside ? "-translate-y-1/2" : `-translate-x-1/2 ${place.above ? "-translate-y-full" : ""}`}`}
          >
            {words}
          </span>,
          document.body,
        )}
    </span>
  );
}
