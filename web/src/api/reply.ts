import type { Message } from "./types";

/** The commands that can end the waiting of a run. */
const DECIDES = /^\s*\/(approve|send-back|change|answer|again|stop|resume|new-app)\b/;

/**
 * What the factory said to the last decision, if the run still waits since before it. Then the
 * decision was refused, or it isn't enough yet, such as the first of two approvals.
 */
export function replyTo(messages: Message[], since: string | null): Message | null {
  const last = messages.filter((one) => !one.factory && DECIDES.test(one.body)).at(-1);
  if (!since || !last || Date.parse(last.at) < Date.parse(since)) return null;
  return messages.slice(messages.indexOf(last) + 1).find((one) => one.factory) ?? null;
}
