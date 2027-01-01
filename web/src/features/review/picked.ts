import type { Basic, BasicAsk, Basics, Detail, Milestone, Review } from "../../api/types";
import { many } from "../../format";

/** Writes their own wish instead of one of the choices. */
export const OWN = -1;

/** How a list of choices starts, and what stands before a person's own words in it. `review.py` knows both. */
const CHOICES = "Please change these points.";
const OWN_WORDS = "In my own words:";
const CUT_WORDS = "The cut into milestones:";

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
  /** The place of the answer to each question about the standard features, or OWN. */
  basics: Record<number, number>;
  basicsOwn: Record<number, string>;
  /** What should be different about the cut into milestones. Nothing while it stays. */
  cut?: string;
}

/** The questions about the standard features of a product, if this gate has any. */
export const asksOf = (review: Review): BasicAsk[] => review.basics?.asks ?? [];

export function start(review: Review): Picked {
  const faults = Object.fromEntries(review.faults.map((fault, at) => [at, fault.open]));
  // Like a fault: what the reviewer doubts is put right, unless a person says otherwise.
  const basics = Object.fromEntries(asksOf(review).flatMap((ask, at) => (ask.why === "assumed" ? [] : [[at, 0]])));
  return { step: 0, seen: [], decided: {}, own: {}, numbers: {}, faults, rules: {}, more: "", agent: "", basics, basicsOwn: {} };
}

/** "Basics" is all the standard features at a glance, and "Basic" one question about them. */
export type Part = "Look" | "Milestones" | "Decide" | "Basics" | "Basic" | "Numbers" | "Faults" | "Details" | "Finish";

/** The pieces that a large product is built in, if this gate proposes any. */
export const milestonesOf = (review: Review): Milestone[] => review.milestones ?? [];

/** Who cuts a product into milestones. */
export const PLANNER = "product-planner";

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
    ...one("Milestones", milestonesOf(review).length > 0),
    ...review.decisions.map((_, at): Step => ({ part: "Decide", at })),
    ...one("Basics", Boolean(review.basics)),
    ...asksOf(review).map((_, at): Step => ({ part: "Basic", at })),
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

/** How a standard feature stands, in the words of somebody who isn't a programmer. */
export function standOf({ state, words, name }: Pick<Basic, "state" | "words" | "name">): string {
  const more = words && `: ${words}`;
  switch (state) {
    // For a question, the requirement that builds it is the answer.
    case "built": return name.endsWith("?") && words ? `Built in${more}` : "Built in";
    case "decided": return words;
    case "later": return `Left for later${more}`;
    case "unfit": return `Doesn't fit this product${more}`;
    case "out": return `You took it out${more}`;
    default: return "Nobody dealt with it yet";
  }
}

/** How many standard features there are, and how many stand in which way. Those with a question count only there. */
export function countsOf({ points, asks }: Basics) {
  const calm = points.filter((one) => one.ask < 0);
  const of = (state: Basic["state"]) => calm.filter((one) => one.state === state).length;
  const asked = points.length - calm.length;
  return { all: points.length, built: of("built"), decided: of("decided"), asked, later: of("later"), unfit: of("unfit"), out: of("out"), product: asks.length - asked };
}

/** All of it in one or two sentences. */
export function sentenceOf(basics: Basics): string {
  const { all, built, decided, asked, later, unfit, out, product } = countsOf(basics);
  const is = (count: number) => (count === 1 ? "is" : "are");
  const parts = [
    built > 0 && `${built} ${is(built)} built in`,
    decided > 0 && `${decided} ${is(decided)} as you decided`,
    asked > 0 && `${asked} ${asked === 1 ? "needs" : "need"} a word from you`,
    later > 0 && `${later} ${is(later)} left for later`,
    unfit > 0 && `${unfit} ${unfit === 1 ? "doesn't" : "don't"} fit this product`,
    out > 0 && `you took ${out} out`,
  ].filter(Boolean);
  const example = basics.example && `, such as ${basics.example}`;
  // One part of a planned product brings only its share. The plan, which a person approved, gave the rest to other parts.
  const first = basics.part
    ? `This part of the product brings ${many(all, "basic thing")} that products like this one are expected to have${example}. The plan gives the others to other parts.`
    : `Products like this one are expected to have ${many(all, "basic thing")}${example}.`;
  const second = parts.length > 0 ? ` ${parts.join(", ").replace(/, ([^,]*)$/, " and $1")}.` : "";
  const third = product > 0 ? ` ${many(product, "more question")} ${is(product)} about the product itself.` : "";
  return first + second + third;
}

/** What a person can say to a question about a standard feature. Their own words come after these. */
export function answersOf(ask: BasicAsk): { name: string; means: string }[] {
  if (ask.why === "assumed") return [{ name: "That's right", means: "Keep it as it is" }];
  if (ask.why === "doubted") return [
    { name: "Put it right", means: "The agents correct it, and you see this gate once more" },
    { name: "Leave it as it is", means: standOf(ask) },
  ];
  return [
    { name: "Deal with it", means: "The agents build it, or say why this product doesn't need it" },
    { name: "Leave it out", means: "The product goes on without it" },
  ];
}

export const isAnswered = (picked: Picked, at: number) =>
  picked.basics[at] !== undefined && (picked.basics[at] !== OWN || Boolean(picked.basicsOwn[at]?.trim()));

/** In a few words, what a person said to one of these questions. */
export function answered(review: Review, picked: Picked, at: number): string {
  if (!isAnswered(picked, at)) return "";
  const pick = picked.basics[at]!;
  return pick === OWN ? picked.basicsOwn[at]!.trim() : (answersOf(asksOf(review)[at]!)[pick]?.name ?? "");
}

/** What there is to look through besides the decisions. */
export function others(review: Review): { part: Part; words: string }[] {
  const { points, rules } = rulesOf(review);
  const { fresh, before } = faultsOf(review);
  const faults = fresh === 0 ? `${many(before, "known fault")} from before` : many(fresh, before > 0 ? "new fault" : "known fault");
  const features = review.basics?.points.length ?? 0;
  const asks = asksOf(review).length;
  const pieces = milestonesOf(review).length;
  const all: [Part, number, string][] = [
    ["Milestones", pieces, many(pieces, "milestone")],
    ["Basics", features, `${many(features, "standard feature")}${asks > 0 ? ` (${asks} ${asks === 1 ? "needs" : "need"} a word from you)` : ""}`],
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
  const basics = asksOf(review).map((ask, at): Change => {
    const pick = picked.basics[at];
    const own = (picked.basicsOwn[at] ?? "").trim();
    const title = ask.title || ask.name;
    // The agents know a standard feature by where it stands. A person never reads that but here.
    if (pick === OWN) return { part: "Basic", at, title, words: own, order: own && `${ask.place}: ${quiet(ask.name)} ${own} (it was: ${quiet(standOf(ask))})` };
    const words = pick === 0 ? answersOf(ask)[0]!.name : "";
    if (pick === 0 && ask.why === "doubted") return { part: "Basic", at, title, words, order: `Put this right. ${ask.texts.map(quiet).join(" Also reported as: ")}` };
    if (pick === 0 && ask.why === "open") return { part: "Basic", at, title, words, order: `${ask.place}: nobody dealt with this. Build it, or say why this product doesn't need it: ${quiet(ask.name)}` };
    return { part: "Basic", at, title, words, order: "" };
  });
  const more = picked.more.trim();
  const also: Change = { part: "Finish", at: 0, title: "Also", words: more, order: more && `${OWN_WORDS} ${more}` };
  const asked = (picked.cut ?? "").trim();
  const cut: Change = { part: "Milestones", at: 0, title: "Milestones", words: asked, order: asked && `${CUT_WORDS} ${asked}` };
  const all = [cut, ...decisions, ...basics, ...numbers, ...faults, ...rules, also];
  // One report can be about two standard features. It is sent once.
  return all.filter((one, at) => one.order && all.findIndex((other) => other.order === one.order) === at);
}

/** "Who can join? Anyone", and "Speed: 1 second" for what isn't a question. */
const together = (title: string, words: string) => quiet(`${title.trim()}${/[?!.:]$/.test(title.trim()) ? "" : ":"} ${words}`);

/** The decisions that a person made, so that nobody asks about them again. */
function settled(review: Review, picked: Picked): string[] {
  const decisions = review.decisions.flatMap((point, at) => {
    const choice = chosen(review, picked, at);
    return choice ? [together(point.title, choice)] : [];
  });
  // What stays as it is was decided too. What changes is an order, and stands there.
  const basics = asksOf(review).flatMap((ask, at) => {
    const pick = picked.basics[at];
    if (ask.why === "assumed" && pick === 0) return [together(ask.name, standOf(ask))];
    return ask.why !== "assumed" && pick === 1 ? [together(ask.name, `stays as it is (${standOf(ask)})`)] : [];
  });
  return [...decisions, ...basics];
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
  // Only the cut is to change, so the requirements stay and the planner cuts again.
  const orders = changes(review, picked);
  const planner = who.find((one) => one.agent === PLANNER);
  if (planner && orders.length === 1 && orders[0]!.part === "Milestones") return planner.agent;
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
  const basics = asksOf(review).map((ask, at) => `${ask.title || ask.name} ${answered(review, picked, at) || `Not decided. Now: ${standOf(ask)}`}`);
  return [
    `# Review: ${summary.title}\n`,
    `Request ${summary.issue ?? summary.id}, ${new Date().toLocaleString()}\n`,
    list("Milestones", listed(milestonesOf(review).map((one) => `${one.id}, ${one.name}: ${one.done_when.join(" ")}`))),
    list("Decisions", listed(decisions)),
    list("Standard features", review.basics ? [`${sentenceOf(review.basics)}\n`, ...listed(basics)] : []),
    list("To change", numbered(changes(review, picked).map((one) => one.order))),
    list("Numbers", listed(numbers)),
    list("Known faults", listed(faults(true))),
    list("Known faults from before the last approval", listed(faults(false))),
    ...review.themes.map((theme) => list(theme.title, listed(theme.rules.map((rule) => rule.plain || rule.text)))),
  ].filter(Boolean).join("\n");
}
