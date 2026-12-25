import type { Question } from "../../api/types";

/** The person writes their own answer. */
export const OWN = "\u0000own";

/** Nothing is chosen yet. */
export const NONE = "\u0000none";

export interface Reply {
  /** "" takes the suggestion. Otherwise a choice, OWN or NONE. */
  pick: string;
  /** For questions where several choices can be true. */
  ticked: string[];
  own: string;
}

export const same = (one: string, two: string) => one.trim().toLowerCase() === two.trim().toLowerCase();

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

/** Longer questions than this show only the question itself in bold. */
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

/** What to send for one question: null keeps the suggestion, and "" is not answered yet. */
export function answerTo(question: Question, reply: Reply): string | null {
  const ticks = suggestedTicks(question);
  if (ticks) {
    const extra = tidy(reply.own);
    const untouched = reply.ticked.length === ticks.length && ticks.every((tick) => reply.ticked.includes(tick));
    if (untouched && !extra) return null;
    const all = question.choices.filter((choice) => reply.ticked.includes(choice));
    if (extra) all.push(extra);
    return `My choice: ${all.join("; ") || "none of these"}`;
  }
  if (reply.pick === "") return null;
  if (reply.pick === NONE) return "";
  if (reply.pick === OWN) return tidy(reply.own);
  // "Yes" alone would read as "yes to your suggestion".
  return `My choice: ${tidy(reply.pick)}`;
}

export function compose(questions: Question[], replies: Reply[]) {
  const answers = questions.map((question, index) => ({ number: question.number, text: answerTo(question, replies[index]!) }));
  const changed = answers.filter((answer) => answer.text);
  return {
    // Skipping a question accepts its suggestion, so only the changes are sent.
    text: changed.map((answer) => `${answer.number}: ${answer.text}`).join("\n") || "ok",
    changed: changed.length,
    missing: answers.filter((answer) => answer.text === "").map((answer) => answer.number),
  };
}
