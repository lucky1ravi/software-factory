import type { Question } from "../../api/types";
import { questionsLink } from "../../router";
import Rows from "../flow/Rows";
import Title from "../flow/Title";
import { answerTo, isPicked, OWN, type Reply } from "./answers";

interface Props {
  id: string;
  questions: Question[];
  replies: Reply[];
  /** The places of the questions that this person had on their screen. */
  seen: number[];
  /** This person may send the answers. */
  can: boolean;
}

/** Every answer in one place, with what the person wrote themselves first. */
export default function CheckStep({ id, questions, replies, seen, can }: Props) {
  const all = questions.map((one, at) => {
    const answer = answerTo(one, replies[at]!);
    // Somebody who chose their own words, but has none yet, may have done that by accident.
    const chose = (one.suggested || one.choices.length > 0) && isPicked(one, replies[at]!, OWN);
    const open = chose ? 'You chose "Something else", but wrote nothing yet' : "No answer yet";
    return { at, answer, title: one.question, words: answer || (answer === null ? one.suggested : open), href: questionsLink(id, at), link: answer === "" ? "Answer" : "Change" };
  });
  const missing = all.filter(({ answer }) => answer === "");
  const kept = all.filter(({ answer }) => answer === null);
  let about = "The agents build on them. You can still change each one.";
  if (missing.length > 0) about = "Answer the first ones here, then you can send them all.";
  if (!can) about = "You can look at them, but only an approver or the person who sent this request can answer.";
  return (
    <>
      <Title about={about}>Check your answers</Title>
      <div className="one-by-one max-w-3xl space-y-6">
        <Rows title="Still to answer" about="The agent can't go on without them." rows={missing} />
        <Rows title="Your own answers" rows={all.filter(({ answer }) => answer)} />
        <Rows title="Suggestions that you kept" rows={kept.filter(({ at }) => seen.includes(at))} />
        <Rows title="Not looked at yet" about="If you send now, these suggestions count as your answers." rows={kept.filter(({ at }) => !seen.includes(at))} />
      </div>
    </>
  );
}
