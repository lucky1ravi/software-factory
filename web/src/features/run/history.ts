import type { Detail, Message } from "../../api/types";

export type Who = "agent" | "person" | "factory";

export interface Entry {
  key: string;
  at: string;
  who: Who;
  /** The agent's number. Other entries have none. */
  number: string | null;
  name: string;
  action: string;
  preview: string;
  body: string;
  /** The lines of the run's own record that belong to this entry. */
  record: string[];
  problem: boolean;
}

/** A program's words are this long after what caused them, at most. */
const SAME_MOMENT = 2 * 60_000;
/** The factory's short reply to a command. */
const REPLY_WITHIN = 3 * 60_000;

const AGENT = /^Agent (\d+) \(([^)]+)\)\s+(.*)$/;
const COMMAND = /^\s*\/(approve|send-back|change|answer|again|stop|resume|limit|good|wrong|lesson|known|new-app)\b[ \t]*/;
const PROBLEM = /didn't finish|fails a check|couldn't|refused|went wrong/i;
/** The first sentence, and what follows it. A dot inside a file's name doesn't end one. */
const SENTENCE = /^(.*?[.:])(?:\s+(.*))?$/;
const GATE = /\*\*(Gate \d[^*]*?)\. Your decision is needed\.\*\*/;

const DID: Record<string, string> = {
  approve: "approved", "send-back": "sent the work back", change: "changed the request", answer: "answered",
  again: "asked for another try", stop: "stopped the run", resume: "resumed the run", limit: "changed the money limit",
  good: "praised an agent", wrong: "corrected an agent", lesson: "decided on a lesson", known: "switched a known mistake", "new-app": "asked for a new app",
};

/** One line of Markdown as plain words, without the mark of a heading or a list. */
const plain = (line: string) =>
  line.trim().replace(/\*\*|`/g, "").replace(/^(?:#+|[-*]|\d+\.)\s+/, "").replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").trim();
/** "@name This has waited" only calls somebody. "@name approved it" is about them. */
const uncalled = (line: string) => line.replace(/^@\S+\s+(?=[A-Z])/, "").replace(/^@/, "");
const sentence = (text: string) => text.replace(/[.:]$/, "");
/** The first line of words. The rows of a table say nothing on their own. */
const firstLine = (text: string) => plain(text.split("\n").find((line) => line.trim() && !line.trim().startsWith("|")) ?? "");
const between = (one: string, other: string) => Math.abs(Date.parse(one) - Date.parse(other));

function fromMessage(message: Message): Entry {
  const base = { key: `m${message.id}`, at: message.at, number: null, record: [] as string[], problem: false };
  if (!message.factory) {
    const command = COMMAND.exec(message.body);
    let body = message.body.slice(command?.[0].length ?? 0);
    // Some people type the command into the box, so it was written twice.
    body = body.replace(COMMAND, "").trim();
    const gate = /^gate-(\d)\b[ \t]*/.exec(body);
    if (gate) body = body.slice(gate[0].length).trim();
    let action = command ? DID[command[1]!]! : "commented";
    if (gate && command?.[1] === "approve") action = `approved gate ${gate[1]}`;
    if (gate && command?.[1] === "send-back") action = `sent gate ${gate[1]} back`;
    return { ...base, who: "person", name: message.by, action, preview: firstLine(body), body };
  }
  const lines = message.body.trim().split("\n");
  const first = uncalled(plain(lines[0] ?? ""));
  const [, head = first, lead = ""] = SENTENCE.exec(first) ?? [];
  const rest = [lead, lines.slice(1).join("\n").trim()].filter(Boolean).join("\n\n");
  const agent = AGENT.exec(head);
  const gate = GATE.exec(rest);
  return {
    ...base,
    who: agent ? "agent" : "factory",
    number: agent?.[1] ?? null,
    name: agent?.[2] ?? "Factory:",
    action: sentence(agent?.[3] ?? head),
    preview: gate ? `Your decision at ${gate[1]}` : firstLine(rest),
    body: rest,
    problem: PROBLEM.test(head),
  };
}

/** A line of the run's record, in plain words. */
function said(what: string): string {
  const waits = /^waits: (\w+) ?(.*)$/.exec(what);
  if (waits) {
    const [, kind, on] = waits;
    if (kind === "answer") return "waits for an answer";
    if (kind === "plan") return "waits: the Claude plan is used up";
    if (kind === "gate") return `waits for approval at ${on!.replace("-", " ")}`;
    if (kind === "decision") return "waits for your decision";
    return `waits: ${on}`;
  }
  const readable = what
    .replace(/\bgate-(\d)\b/g, "gate $1")
    .replace(/ back to ([a-z]+(?:-[a-z]+)*)$/, (_, agent: string) => ` back to the ${agent.replace(/-/g, " ")}`);
  return readable.replace(/https?:\/\/\S+\/(issues|pull)\/(\d+)/, (_, kind: string, n: string) => `${kind === "pull" ? "pull request" : "request"} #${n}`);
}

/** Everything that happened in a run, newest first, each thing once. */
export function activity(messages: Message[], log: Detail["log"]): Entry[] {
  const entries: Entry[] = [];
  for (const message of [...messages].sort((a, b) => Date.parse(a.at) - Date.parse(b.at))) {
    const entry = fromMessage(message);
    const last = entries[entries.length - 1];
    // Something that went wrong gets its own line, or it is hidden inside what you did.
    const short = entry.who === "factory" && !entry.problem;
    const reply = short && last?.who === "person" && between(entry.at, last.at) <= REPLY_WITHIN;
    if (reply) {
      last.body = [last.body, `**Factory:** ${message.body.trim()}`].filter(Boolean).join("\n\n---\n\n");
    } else {
      entries.push(entry);
    }
  }
  const alone: Entry[] = [];
  log.forEach((line, index) => {
    const byFactory = line.by === "control program";
    const nearest = entries.reduce<Entry | null>(
      (best, entry) => (between(entry.at, line.at) <= (best ? between(best.at, line.at) : SAME_MOMENT) ? entry : best),
      null,
    );
    if (nearest) {
      nearest.record.push(`${byFactory ? "Factory" : line.by}: ${said(line.what)}`);
      return;
    }
    alone.push({
      key: `l${index}`, at: line.at, who: byFactory ? "factory" : "person", number: null,
      name: !byFactory ? line.by : /^[A-Z]/.test(line.what) ? "Factory:" : "Factory", action: said(line.what), preview: "", body: "", record: [], problem: PROBLEM.test(line.what),
    });
  });
  return [...entries, ...alone].sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
}

export function day(iso: string, now: Date = new Date()): string {
  const then = new Date(iso);
  if (then.toDateString() === now.toDateString()) return "Today";
  return then.toLocaleDateString([], { day: "numeric", month: "short", year: "numeric" });
}

export const clock = (iso: string): string => new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
