import { useState } from "react";

import { useNow } from "../../api/queries";
import type { CommandName, Detail } from "../../api/types";
import { questionsLink, reviewLink } from "../../router";
import type { Coming } from "./Sent";

/** What a person sent at the end of the way, and what happens then. */
export interface End {
  kind: "approve" | "send-back" | "answer";
  title: string;
  about: string;
  coming: Coming[];
}

/** What ends the waiting. */
const ENDS: Record<"gate" | "answer", CommandName[]> = { gate: ["approve", "send-back"], answer: ["answer"] };

/**
 * The end holds until the run waits for this person again: with something new, or because the
 * factory refused what they sent. `usual` says what to show for something sent from another page.
 */
export function useEnd({ summary, seen }: Detail, waiting: "gate" | "answer", usual: (command: CommandName) => End) {
  const waits = summary.waiting === waiting;
  const [end, setEnd] = useState<End | null>(null);
  // The factory needs about a minute to pick it up. Until then the run looks as before.
  const sent = useNow().sentOf(summary, seen);
  const over = waits && !sent ? null : (end ?? (sent && ENDS[waiting].includes(sent) ? usual(sent) : null));
  const finish = (said: End) => {
    setEnd(said);
    // The next time, it begins at the first step.
    window.location.replace(waiting === "gate" ? reviewLink(summary.id) : questionsLink(summary.id));
  };
  return { over, waits, finish };
}
