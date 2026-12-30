import { useEffect, useRef, useState } from "react";

import { IconButton } from "./Button";
import Icon, { type IconName } from "./Icon";

export interface MenuItem {
  icon: IconName;
  label: string;
  onPick: () => void;
}

/** What is needed now and then, behind one button. */
export default function Menu({ label, items }: { label: string; items: MenuItem[] }) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const outside = (event: Event) => !box.current?.contains(event.target as Node) && setOpen(false);
    document.addEventListener("pointerdown", outside);
    document.addEventListener("focusin", outside);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("focusin", outside);
    };
  }, [open]);
  if (items.length === 0) return null;
  return (
    <div
      ref={box}
      className="relative"
      onKeyDown={(event) => {
        if (event.key !== "Escape" || !open) return;
        event.stopPropagation();
        setOpen(false);
        box.current?.querySelector("button")?.focus();
      }}
    >
      <IconButton icon="more" label={label} aria-expanded={open} onClick={() => setOpen(!open)} />
      {open && (
        <ul className="pop absolute top-full right-0 z-30 mt-1 w-max max-w-[min(20rem,calc(100vw-2rem))] rounded-xl border border-rule bg-sheet p-1.5 shadow-pop">
          {items.map((item) => (
            <li key={item.label}>
              <button
                type="button"
                onClick={() => {
                  setOpen(false);
                  item.onPick();
                }}
                className="flex min-h-9 w-full items-center gap-3 rounded-lg px-2.5 text-left font-medium hover:bg-soft pointer-coarse:min-h-11"
              >
                <Icon name={item.icon} size={18} className="text-mute" />
                {item.label}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
