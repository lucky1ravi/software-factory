import { useCallback, useEffect, useRef, useState } from "react";

/** What went wrong with keeping, in words for people. */
const FULL = "This browser has no room left, so this wasn't saved. Delete something, and try again.";
const NEVER = "This browser doesn't let the page save anything. What you type is gone when you close it.";
const BROKEN = "What was saved here can't be read any more, so the list starts empty. The old text is still in this browser.";

interface Read<T> {
  value: T;
  problem: string;
}

/** What this browser refused to keep. It's only here, so all pages and the next change start from it. */
const unsaved = new Map<string, unknown>();
/** For tests: what couldn't be saved in one of them isn't for the next. */
export const forget = () => unsaved.clear();

function read<T>(name: string, first: T, fits: (found: unknown) => found is T): Read<T> {
  if (unsaved.has(name)) {
    return { value: unsaved.get(name) as T, problem: NEVER };
  }
  let text: string | null;
  try {
    text = localStorage.getItem(name);
  } catch {
    return { value: first, problem: NEVER };
  }
  if (text === null) {
    return { value: first, problem: "" };
  }
  try {
    const found: unknown = JSON.parse(text);
    if (fits(found)) {
      return { value: found, problem: "" };
    }
  } catch {
    // Said below.
  }
  // Never thrown away: somebody may still be able to save it.
  try {
    localStorage.setItem(`${name}-unreadable`, text);
  } catch {
    return { value: first, problem: NEVER };
  }
  return { value: first, problem: BROKEN };
}

/**
 * Something that stays in this browser, also after it was closed. `fits` checks what is found,
 * because an older version of the page may have saved it. Always show `problem` on the page:
 * nobody should believe that something is saved when it isn't.
 *
 * `change` throws when there is no room, and then nothing has changed. FormPanel, Confirm and
 * Menu say so by themselves. Anywhere else, call it inside `useKit().attempt`, and say "Saved"
 * only after it.
 *
 * A change is a function of what is there now, so that a second open tab loses nothing. It
 * also works after its page was closed, such as for "Undo" in a message.
 */
export function useKept<T>(name: string, first: T, fits: (found: unknown) => found is T) {
  const [{ value, problem }, setRead] = useState(() => read(name, first, fits));
  const rules = useRef({ first, fits });
  rules.current = { first, fits };
  useEffect(() => {
    const look = (event: StorageEvent) => {
      // Without a name, everything was deleted at once.
      if (event.key === name || event.key === null) {
        setRead(read(name, rules.current.first, rules.current.fits));
      }
    };
    window.addEventListener("storage", look);
    return () => window.removeEventListener("storage", look);
  }, [name]);
  const change = useCallback(
    (how: (now: T) => T): void => {
      const next = how(read(name, rules.current.first, rules.current.fits).value);
      try {
        localStorage.setItem(name, JSON.stringify(next));
        unsaved.delete(name);
      } catch (error) {
        if (error instanceof DOMException && error.name === "QuotaExceededError") {
          throw new Error(FULL, { cause: error });
        }
        unsaved.set(name, next);
      }
      // The browser tells only the other tabs. This tells whatever shows it here.
      window.dispatchEvent(new StorageEvent("storage", { key: name }));
    },
    [name],
  );
  return { value, change, problem };
}
