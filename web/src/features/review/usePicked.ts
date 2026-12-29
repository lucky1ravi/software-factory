import { useEffect, useState } from "react";

import type { Review } from "../../api/types";
import { start, type Picked } from "./picked";

interface Kept {
  seen: string;
  picked: Partial<Picked>;
}

const key = (id: string) => `review:${id}`;

function read(id: string, seen: string): Partial<Picked> | null {
  try {
    const kept = JSON.parse(localStorage.getItem(key(id)) ?? "null") as Kept | null;
    // Choices count only for what the person saw. Once the run moves on, they start again.
    return kept?.seen === seen ? kept.picked : null;
  } catch {
    return null;
  }
}

/** Whether somebody began this review on this device. */
export const isStarted = (id: string, seen: string) => (read(id, seen)?.step ?? 0) > 0;

export function forget(id: string): void {
  try {
    localStorage.removeItem(key(id));
  } catch {
    // A browser that keeps nothing has nothing to forget.
  }
}

/** The choices of this person, kept on this device until the run moves on. */
export function usePicked(id: string, seen: string, review: Review) {
  const [picked, setPicked] = useState<Picked>(() => ({ ...start(review), ...read(id, seen) }));
  useEffect(() => {
    try {
      localStorage.setItem(key(id), JSON.stringify({ seen, picked } satisfies Kept));
    } catch {
      // The review works without it, until the page is closed.
    }
  }, [id, seen, picked]);
  const change = (part: Partial<Picked>) => setPicked((old) => ({ ...old, ...part }));
  return { picked, change, again: () => setPicked(start(review)) };
}
