import { useEffect, useState } from "react";

/** Where a person is, in what goes one thing at a time. */
interface Place {
  step: number;
  /** The places of the steps that were on the screen. */
  seen: number[];
}

interface Kept<T> {
  /** Since when the run waits. The next time that it waits, there is something new. */
  since: string;
  /** Something was chosen, or a person went on. A look at the first step isn't a beginning. */
  begun: boolean;
  picked: Partial<T>;
}

function read<T>(name: string, since: string): Kept<T> | null {
  try {
    const kept = JSON.parse(localStorage.getItem(name) ?? "null") as Kept<T> | null;
    // Choices count only for what a person saw. For something new, they start again.
    return kept?.since === since ? kept : null;
  } catch {
    return null;
  }
}

/** Whether somebody began this on this device. */
export const isStarted = (name: string, since: string | null) => Boolean(read(name, since ?? "")?.begun);

/** Throws the choices away once the run doesn't wait for them any more. Until then the factory may refuse them. */
export function useForget(name: string, over: boolean) {
  useEffect(() => {
    if (!over) return;
    try {
      localStorage.removeItem(name);
    } catch {
      // A browser that keeps nothing has nothing to forget.
    }
  }, [name, over]);
}

/** What this person chose so far, kept on this device until the run moves on. */
export function useChoices<T extends Place>(name: string, since: string, start: () => T) {
  const [kept, setKept] = useState(() => {
    const before = read<T>(name, since);
    return { begun: Boolean(before?.begun), picked: { ...start(), ...before?.picked } as T };
  });
  useEffect(() => {
    try {
      localStorage.setItem(name, JSON.stringify({ since, ...kept } satisfies Kept<T>));
    } catch {
      // It works without, until the page is closed.
    }
  }, [name, since, kept]);
  return {
    picked: kept.picked,
    change: (part: Partial<T>) => setKept((old) => ({ begun: true, picked: { ...old.picked, ...part } })),
    /** A step is on the screen. The next visit goes on there. */
    visit: (step: number) =>
      setKept(({ begun, picked }) => ({ begun: begun || step > 0, picked: { ...picked, step, seen: [...new Set([...picked.seen, step])] } })),
    again: () => setKept({ begun: false, picked: start() }),
  };
}
