import type { Question } from "../../api/types";
import Choices from "../flow/Choices";
import Title from "../flow/Title";
import { answerTo, isPicked, optionsOf, OWN, parts, suggestedTicks, type Reply } from "./answers";

interface Props {
  question: Question;
  reply: Reply;
  /** The first question explains how it works. */
  first: boolean;
  onChoose: (at: number) => void;
  onWrite: (text: string) => void;
}

/** One question, with every answer that the agent thought of. */
export default function QuestionStep({ question, reply, first, onChoose, onWrite }: Props) {
  const [before, asked, after] = parts(question.question);
  const many = suggestedTicks(question) !== null;
  const how = many ? "More than one can be true." : first && question.suggested ? "A suggested answer is chosen already. Keep it, or choose another one." : "";
  return (
    <>
      <Title lead={before} about={[after, how].filter(Boolean).join(" ")}>{asked}</Title>
      <Choices
        legend={question.question}
        many={many}
        options={optionsOf(question).map(({ value, text, suggested }) => ({ name: text, suggested, chosen: isPicked(question, reply, value) }))}
        onChoose={onChoose}
        own={{
          chosen: isPicked(question, reply, OWN),
          value: reply.own,
          label: "Your own answer",
          hint: question.suggested ? 'Your answer, or "yes, but …" to change a part' : "Your answer",
          start: many ? undefined : question.suggested,
          onChange: onWrite,
        }}
      />
      {many && answerTo(question, reply) === "none of these" && <p role="status" className="mt-3 text-mute">Nothing is ticked, so your answer is "none of these".</p>}
    </>
  );
}
