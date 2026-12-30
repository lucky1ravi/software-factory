import type { Question } from "../../api/types";

/** The person writes their own answer. */
export const OWN = "\u0000own";

/** Nothing is chosen yet. */
export const NONE = "\u0000none";

export interface Reply {
  /** "" takes the suggestion. Otherwise a choice, OWN or NONE. */
  pick: string;
  /** For questions where several choices can be true. OWN is one of them. */
  ticked: string[];
  own: string;
}

const same = (one: string, two: string) => one.trim().toLowerCase() === two.trim().toLowerCase();

/** The choices that the suggestion ticks, or null if this isn't a question with ticks. */
export function suggestedTicks(question: Question): string[] | null {
  if (!question.many) return null;
  const parts = question.suggested.split(";").filter((part) => part.trim());
  const ticks = parts.map((part) => question.choices.find((choice) => same(choice, part)));
  // A suggestion in other words can't be shown as ticks without losing some of it.
  return ticks.length > 0 && ticks.every((tick) => tick !== undefined) ? (ticks as string[]) : null;
}

export function start(question: Question): Reply {
  const unchosen = question.choices.length > 0 ? NONE : OWN;
  return { pick: question.suggested ? "" : unchosen, ticked: suggestedTicks(question) ?? [], own: "" };
}

export interface Option {
  /** What it sets as the reply's pick, or what it ticks. */
  value: string;
  text: string;
  suggested: boolean;
}

/** What can be chosen, in the order of the agent. A suggestion in its own words comes first. */
export function optionsOf(question: Question): Option[] {
  const ticks = suggestedTicks(question);
  if (ticks) return question.choices.map((choice) => ({ value: choice, text: choice, suggested: ticks.includes(choice) }));
  const suggestion = question.suggested ? [{ value: "", text: question.suggested, suggested: true }] : [];
  const offered = question.choices.find((choice) => same(choice, question.suggested));
  const others = question.choices.map((choice) => (choice === offered ? suggestion[0]! : { value: choice, text: choice, suggested: false }));
  return offered ? others : [...suggestion, ...others];
}

/** Longer questions than this show only the question itself in large letters. */
const LONG = 140;

/**
 * Splits a long question into what comes before the question, the question, and what follows.
 * The question is the last sentence with a question mark, or else the first sentence.
 */
export function parts(text: string): [string, string, string] {
  if (text.length <= LONG) return ["", text, ""];
  // A new sentence starts with a capital, so that "e.g. this" and "2.5" stay together.
  const sentences = text.split(/(?<=[.?!])\s+(?=[A-Z"'(])/);
  const asked = sentences.map((one) => one.endsWith("?")).lastIndexOf(true);
  const at = Math.max(asked, 0);
  return [sentences.slice(0, at).join(" "), sentences[at]!, sentences.slice(at + 1).join(" ")];
}

/** One line, without a full stop: "at most 5." before "2:" would read as a question's number. */
const tidy = (text: string) => text.replace(/\s+/g, " ").trim().replace(/[.\s]+$/, "");

/** The same reply with one more choice, or with one less where several can be true. */
export function pick(question: Question, reply: Reply, value: string): Reply {
  if (!suggestedTicks(question)) return { ...reply, pick: value };
  const { ticked } = reply;
  return { ...reply, ticked: ticked.includes(value) ? ticked.filter((one) => one !== value) : [...ticked, value] };
}

export const isPicked = (question: Question, reply: Reply, value: string) =>
  suggestedTicks(question) ? reply.ticked.includes(value) : reply.pick === value;

/** What a person answers in their own way, or null for the suggestion. "" is not answered yet. */
export function answerTo(question: Question, reply: Reply): string | null {
  const ticks = suggestedTicks(question);
  if (ticks) {
    const all = question.choices.filter((choice) => reply.ticked.includes(choice));
    if (reply.ticked.includes(OWN)) {
      const own = tidy(reply.own);
      return own && [...all, own].join("; ");
    }
    if (all.length === ticks.length && ticks.every((tick) => all.includes(tick))) return null;
    return all.join("; ") || "none of these";
  }
  if (reply.pick === "") return null;
  if (reply.pick === NONE) return "";
  return tidy(reply.pick === OWN ? reply.own : reply.pick);
}

/** Their own words go as they are. "Yes" as a choice would read as "yes to your suggestion". */
const sent = (question: Question, reply: Reply, answer: string) =>
  reply.pick === OWN && !suggestedTicks(question) ? answer : `My choice: ${answer}`;

export function compose(questions: Question[], replies: Reply[]) {
  const answers = questions.map((question, at) => ({ question, reply: replies[at]!, answer: answerTo(question, replies[at]!) }));
  const changed = answers.filter(({ answer }) => answer);
  return {
    // Skipping a question accepts its suggestion, so only the changes are sent.
    text: changed.map(({ question, reply, answer }) => `${question.number}: ${sent(question, reply, answer!)}`).join("\n") || "ok",
    changed: changed.length,
    missing: answers.filter(({ answer }) => answer === "").length,
  };
}
