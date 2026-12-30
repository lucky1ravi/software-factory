import { useState } from "react";

function read<T>(name: string): T | null {
  try {
    return JSON.parse(localStorage.getItem(name) ?? "null") as T | null;
  } catch {
    return null;
  }
}

/** How a person likes the screen, such as a small menu. It is the same the next time, on this device. */
export function useKept<T>(name: string, first: T): [T, (value: T) => void] {
  const [value, setValue] = useState<T>(() => read<T>(name) ?? first);
  const keep = (next: T) => {
    setValue(next);
    try {
      localStorage.setItem(name, JSON.stringify(next));
    } catch {
      // Then it lasts until the page is closed.
    }
  };
  return [value, keep];
}
