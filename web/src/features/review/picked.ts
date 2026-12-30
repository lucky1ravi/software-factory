import type { Detail, Review } from "../../api/types";
import { many } from "../../format";

/** Writes their own wish instead of one of the choices. */
export const OWN = -1;

/** How a list of choices starts, and what stands before a person's own words in it. `review.py` knows both. */
const CHOICES = "Please change these points.";
const OWN_WORDS = "In my own words:";

/** What a person chose so far. Everything they didn't touch stays as it is. */
export interface Picked {
  step: number;
  /** The places of the steps that were on the screen. */
  seen: number[];
  /** The place of the choice for each decision, or OWN. */
  decided: Record<number, number>;
  own: Record<number, string>;
  /** Another value for a number, by its place. An empty text changes nothing yet. */
  numbers: Record<string, string>;
  /** Which faults to put right. */
  faults: Record<number, boolean>;
  /** What should be different about a small rule, by its text. */
  rules: Record<string, string>;
  more: string;
  /** Who makes the changes. Empty means the usual one. */
  agent: string;
}

export function start(review: Review): Picked {
  const faults = Object.fromEntries(review.faults.map((fault, at) => [at, fault.open]));
  return { step: 0, seen: [], decided: {}, own: {}, numbers: {}, faults, rules: {}, more: "", agent: "" };
}

export type Part = "Look" | "Decide" | "Numbers" | "Faults" | "Details" | "Finish";

export interface Step {
  part: Part;
  /** Which decision, for the steps that have one. */
  at: number;
}

/** One thing at a time, and only the parts that this gate has. */
export function stepsOf(review: Review): Step[] {
  const one = (part: Part, there: boolean): Step[] => (there ? [{ part, at: 0 }] : []);
  return [
    { part: "Look", at: 0 },
    ...review.decisions.map((_, at): Step => ({ part: "Decide", at })),
    ...one("Numbers", review.targets.length > 0),
    ...one("Faults", review.faults.length > 0),
    ...one("Details", review.themes.length > 0),
    { part: "Finish", at: 0 },
  ];
}

/** Where a part stands among the steps. */
export const placeOf = (review: Review, part: Part, at = 0): number =>
  stepsOf(review).findIndex((step) => step.part === part && step.at === at);

/** How many faults are new since the last approval, and how many a person knew then. */
export function faultsOf(review: Review): { fresh: number; before: number } {
  const fresh = review.faults.filter((fault) => fault.new).length;
  return { fresh, before: review.faults.length - fresh };
}

/** How many points no agent could settle, and how many small rules they filled in. */
export function rulesOf(review: Review): { points: number; rules: number } {
  const count = (undecided: boolean) =>
    review.themes.filter((theme) => theme.undecided === undecided).reduce((sum, theme) => sum + theme.rules.length, 0);
  return { points: count(true), rules: count(false) };
}

/** What there is to look through besides the decisions. */
export function others(review: Review): { part: Part; words: string }[] {
  const { points, rules } = rulesOf(review);
  const { fresh, before } = faultsOf(review);
  const faults = fresh === 0 ? `${many(before, "known fault")} from before` : many(fresh, before > 0 ? "new fault" : "known fault");
  const all: [Part, number, string][] = [
    ["Numbers", review.targets.length, many(review.targets.length, "number")],
    ["Faults", review.faults.length, faults],
    ["Details", points, many(points, "point to check", "points to check")],
    ["Details", rules, many(rules, "small rule")],
  ];
  return all.filter(([, count]) => count > 0).map(([part, , words]) => ({ part, words }));
}

export const isDecided = (picked: Picked, at: number) =>
  picked.decided[at] !== undefined && (picked.decided[at] !== OWN || Boolean(picked.own[at]?.trim()));

/** In a few words, what a person chose for one decision. */
export function chosen(review: Review, picked: Picked, at: number): string {
  if (!isDecided(picked, at)) return "";
  const pick = picked.decided[at]!;
  return pick === OWN ? picked.own[at]!.trim() : (review.decisions[at]!.choices[pick]?.choice ?? "");
}

/** An agent's text on one line. It must not notify anyone, so @ stops being a mention. */
const quiet = (text: string) => text.replace(/\s+/g, " ").trim().replaceAll("@", "@​");

/** One thing that has to be different. */
export interface Change {
  /** Where a person chose it. */
  part: Part;
  /** Which decision. The other parts have one step each. */
  at: number;
  title: string;
  /** In short, for a person. */
  words: string;
  /** What an agent can act on. */
  order: string;
}

/** Everything that has to be different. */
export function changes(review: Review, picked: Picked): Change[] {
  const decisions = review.decisions.map((point, at): Change => {
    const pick = picked.decided[at];
    const order = pick === OWN ? (picked.own[at] ?? "").trim() : quiet(point.choices[pick ?? 0]?.change ?? "");
    return { part: "Decide", at, title: point.title, words: chosen(review, picked, at), order: order && `${quiet(point.title)} ${order}` };
  });
  const numbers = review.targets.map(({ topic, target }, at): Change => {
    const value = (picked.numbers[at] ?? "").trim();
    return { part: "Numbers", at: 0, title: topic, words: `${value} (now: ${target})`, order: value && `${topic}: ${value} (it was: ${quiet(target)})` };
  });
  const faults = review.faults.map((fault, at): Change => {
    // Each report may say something that the others don't.
    const order = picked.faults[at] ? `Put this right. ${fault.texts.map(quiet).join(" Also reported as: ")}` : "";
    return { part: "Faults", at: 0, title: "Fault to put right", words: fault.title, order };
  });
  const rules = review.themes.flatMap((theme) => theme.rules.map(({ title, text }): Change => {
    const wish = (picked.rules[text] ?? "").trim();
    return { part: "Details", at: 0, title: title || text, words: wish, order: wish && `${wish} (${theme.undecided ? "about" : "it was"}: ${quiet(text)})` };
  }));
  const more = picked.more.trim();
  const also: Change = { part: "Finish", at: 0, title: "Also", words: more, order: more && `${OWN_WORDS} ${more}` };
  const all = [...decisions, ...numbers, ...faults, ...rules, also];
  return all.filter((one) => one.order);
}

/** "Who can join? Anyone", and "Speed: 1 second" for what isn't a question. */
const together = (title: string, words: string) => quiet(`${title.trim()}${/[?!.:]$/.test(title.trim()) ? "" : ":"} ${words}`);

/** The decisions that a person made, so that nobody asks about them again. */
function settled(review: Review, picked: Picked): string[] {
  return review.decisions.flatMap((point, at) => {
    const choice = chosen(review, picked, at);
    return choice ? [together(point.title, choice)] : [];
  });
}

const numbered = (lines: string[]) => lines.map((line, at) => `${at + 1}. ${line}`);
const listed = (lines: string[]) => lines.map((line) => `- ${line}`);

/** What goes to the agents. */
export function message(review: Review, picked: Picked): string {
  const orders = changes(review, picked);
  const done = settled(review, picked);
  // Only their own words, as if they had typed them at the gate.
  if (orders.length === 1 && picked.more.trim() && done.length === 0) return picked.more.trim();
  const parts = [`${CHOICES} Everything else stays as it is.\n${numbered(orders.map((one) => one.order)).join("\n")}`];
  if (done.length > 0) parts.push(`This is decided, so don't bring it up again:\n${listed(done).join("\n")}`);
  return parts.join("\n\n");
}

/** What goes into the run's record with an approval. With `asIs`, nobody makes the changes. */
export function record(review: Review, picked: Picked, asIs = false): string {
  const left = asIs ? changes(review, picked).map((one) => together(one.title, one.words)) : [];
  // What has to change isn't decided if it stays as it is.
  const done = settled(review, picked).filter((one) => !left.includes(one));
  return [done.length > 0 && `decided: ${done.join("; ")}`, left.length > 0 && `approved without: ${left.join("; ")}`].filter(Boolean).join(". ");
}

/** Faults that are only on the prototype's screens go to its builder. The rest goes the usual way. */
export function whoCorrects({ review, actions }: Detail, picked: Picked): string {
  const who = actions.send_back_to;
  if (who.some((one) => one.agent === picked.agent)) return picked.agent;
  const ticked = review.faults.filter((_, at) => picked.faults[at]);
  const nothingElse = ticked.length > 0 && ticked.length === changes(review, picked).length;
  const builder = who.find((one) => one.agent === "prototype-builder");
  return (nothingElse && ticked.every((fault) => fault.screen) && builder ? builder : who[0])?.agent ?? "";
}

/** The whole review as a text to keep, or to give to somebody. */
export function asText({ review, summary }: Detail, picked: Picked): string {
  const list = (title: string, lines: string[]) => (lines.length > 0 ? `## ${title}\n\n${lines.join("\n")}\n` : "");
  const decisions = review.decisions.map((point, at) => `${point.title} ${chosen(review, picked, at) || `Not decided. Now: ${point.now}`}`);
  const numbers = review.targets.map((one) =>
    [`${one.topic}: ${one.target}`, one.assumed && "(nobody said this)", one.note && `Assumed: ${one.note}`].filter(Boolean).join(" "),
  );
  const faults = (fresh: boolean) =>
    review.faults.flatMap((fault, at) => {
      const others = fault.also.map((words) => `Also reported: ${words}`);
      const words = [picked.faults[at] ? "To put right:" : "Stays for now:", fault.title, fault.more, ...others];
      return fault.new === fresh ? [words.filter(Boolean).join(" ")] : [];
    });
  return [
    `# Review: ${summary.title}\n`,
    `Request ${summary.issue ?? summary.id}, ${new Date().toLocaleString()}\n`,
    list("Decisions", listed(decisions)),
    list("To change", numbered(changes(review, picked).map((one) => one.order))),
    list("Numbers", listed(numbers)),
    list("Known faults", listed(faults(true))),
    list("Known faults from before the last approval", listed(faults(false))),
    ...review.themes.map((theme) => list(theme.title, listed(theme.rules.map((rule) => rule.text)))),
  ].filter(Boolean).join("\n");
}
