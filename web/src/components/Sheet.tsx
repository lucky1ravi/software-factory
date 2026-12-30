import { useEffect, useId, useRef, type MouseEvent, type ReactNode } from "react";

import { IconButton } from "./Button";
import { leave } from "./motion";

const SIDES = {
  /**
   * To read something without leaving the page. It begins under the tabs, so the button that
   * opened it isn't covered, and another click on the same spot closes it. A phone needs all the room.
   */
  right: {
    look: "from-side ml-auto h-dvh max-h-none w-[min(54rem,100vw)] sm:mt-[calc(var(--bar)+var(--tabs))] sm:h-[calc(100dvh-var(--bar)-var(--tabs))] sm:rounded-tl-2xl",
    out: { transform: "translateX(100%)" },
  },
  /** To fill in something short, or to choose. */
  middle: { look: "pop m-auto max-h-[calc(100dvh-2rem)] w-[min(34rem,calc(100vw-2rem))] rounded-2xl", out: { opacity: 0, transform: "scale(0.98)" } },
};

interface Props {
  title: string;
  about?: ReactNode;
  side?: keyof typeof SIDES;
  /** More buttons beside the one that closes it. */
  tools?: ReactNode;
  onClose: () => void;
  children: ReactNode;
}

/** Something that lies over the page. The page stays where it was. */
export default function Sheet({ title, about, side = "middle", tools, onClose, children }: Props) {
  const name = useId();
  const box = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const it = box.current!;
    if (it.open) return;
    // The browser keeps the keyboard inside it, and closes it with Escape. A test has no such window.
    if (it.showModal) it.showModal();
    else it.setAttribute("open", "");
    // With a keyboard at hand, a person can type at once. On a phone, one would come up unasked.
    if (window.matchMedia?.("(pointer: fine)").matches) it.querySelector<HTMLElement>("input, textarea, select")?.focus();
  }, []);
  const close = () => leave(box.current, SIDES[side].out, onClose);
  return (
    <dialog
      ref={box}
      aria-labelledby={name}
      onCancel={(event) => {
        event.preventDefault();
        close();
      }}
      // A click beside it closes it, as people know it.
      onClick={(event: MouseEvent) => event.target === box.current && close()}
      className={`flex-col overflow-hidden border border-rule bg-sheet p-0 shadow-pop open:flex print:hidden ${SIDES[side].look}`}
    >
      <header className="flex items-center gap-2 border-b border-rule py-2.5 pr-3 pl-5">
        <div className="min-w-0 flex-1 py-1">
          <h2 id={name}>{title}</h2>
          {about && <p className="text-mute">{about}</p>}
        </div>
        {tools}
        <IconButton icon="close" label="Close" onClick={close} />
      </header>
      {/* Something else in it starts at its top. */}
      <div key={title} role="region" aria-labelledby={name} tabIndex={0} className="flex min-h-0 flex-1 flex-col overflow-y-auto p-5 -outline-offset-2 *:shrink-0">{children}</div>
    </dialog>
  );
}
