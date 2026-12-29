import { useEffect, useState } from "react";

import type { Review } from "../../api/types";
import { start, type Picked } from "./picked";

interface Kept {
  /** Since when the gate waits. The next time that it waits, it has new work. */
  since: string;
  picked: Partial<Picked>;
}

const key = (id: string) => `review:${id}`;

function read(id: string, since: string): Partial<Picked> | null {
  try {
    const kept = JSON.parse(localStorage.getItem(key(id)) ?? "null") as Kept | null;
    // Choices count only for the work that a person saw. For new work, they start again.
    return kept?.since === since ? kept.picked : null;
  } catch {
    return null;
  }
}

/** Whether somebody began this review on this device. */
export const isStarted = (id: string, since: string) => (read(id, since)?.step ?? 0) > 0;

export function forget(id: string): void {
  try {
    localStorage.removeItem(key(id));
  } catch {
    // A browser that keeps nothing has nothing to forget.
  }
}

/** The choices of this person, kept on this device until the run moves on. */
export function usePicked(id: string, since: string, review: Review) {
  const [picked, setPicked] = useState<Picked>(() => ({ ...start(review), ...read(id, since) }));
  useEffect(() => {
    try {
      localStorage.setItem(key(id), JSON.stringify({ since, picked } satisfies Kept));
    } catch {
      // The review works without it, until the page is closed.
    }
  }, [id, since, picked]);
  const change = (part: Partial<Picked>) => setPicked((old) => ({ ...old, ...part }));
  return { picked, change, again: () => setPicked(start(review)) };
}
