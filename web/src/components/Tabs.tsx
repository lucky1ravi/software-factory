import { useEffect, useRef, type ReactNode } from "react";

import Icon, { type IconName } from "./Icon";

export interface Tab {
  key: string;
  label: string;
  href: string;
  icon?: IconName;
  count?: number;
  /** Something in it needs this person. */
  attention?: boolean;
}

interface Props {
  /** What these are parts of. */
  label: string;
  tabs: Tab[];
  now: string;
  /** What else belongs to all of them, at the right end. */
  children?: ReactNode;
}

/** The parts of one thing. They stay at the top, on every one of them in the same place. */
export default function Tabs({ label, tabs, now, children }: Props) {
  const bar = useRef<HTMLElement>(null);
  // Where they have no room, the open one still stays in sight.
  useEffect(() => {
    const here = bar.current?.querySelector<HTMLElement>("[aria-current]");
    if (bar.current && here) bar.current.scrollLeft = here.offsetLeft - 16;
  }, [now]);
  return (
    <div className="sticky top-(--bar) z-10 flex items-center gap-3 border-b border-rule bg-sheet px-2 sm:px-4 lg:px-6 print:hidden">
      <nav ref={bar} aria-label={label} className="flex min-w-0 flex-1 overflow-x-auto [scrollbar-width:none]">
        {tabs.map((tab) => (
          <a
            key={tab.key}
            href={tab.href}
            aria-current={tab.key === now ? "page" : undefined}
            className="group relative flex h-(--tabs) shrink-0 items-center gap-2 px-3 font-semibold text-mute max-sm:gap-1.5 max-sm:px-2 max-sm:text-sm transition-colors hover:text-ink aria-[current=page]:text-ink"
          >
            {/* On a phone the names need the room. */}
            {tab.icon && <Icon name={tab.icon} size={18} className="max-sm:hidden" />}
            {tab.label}
            {tab.count !== undefined && (
              <span className={`rounded-full px-1.5 text-[0.8125rem] leading-5 tabular-nums ${tab.attention ? "bg-attn text-attnink" : "bg-soft text-mute max-sm:hidden"}`}>
                {tab.count}
              </span>
            )}
            {tab.attention && tab.count === undefined && (
              <span className="size-2 rounded-full bg-attn"><span className="sr-only">needs you</span></span>
            )}
            {tab.key === now && (
              <span aria-hidden="true" style={{ viewTransitionName: "tab-here" }} className="absolute inset-x-2 -bottom-px h-[3px] rounded-t-full bg-primary" />
            )}
          </a>
        ))}
      </nav>
      {children}
    </div>
  );
}
