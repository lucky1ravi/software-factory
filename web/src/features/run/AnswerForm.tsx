import { useState } from "react";

import type { Question } from "../../api/types";
import Button from "../../components/Button";
import { compose, start } from "./answers";
import QuestionField from "./QuestionField";
import TextForm from "./TextForm";

interface Props {
  questions: Question[];
  disabled: boolean;
  onSend: (text: string) => void;
}

export default function AnswerForm({ questions, disabled, onSend }: Props) {
  // Text that isn't a list of questions gets one box.
  if (questions.length === 0) {
    return <TextForm label="Your answer" button="Send answer" required look="yours" disabled={disabled} onSend={onSend} />;
  }
  return <OneByOne questions={questions} disabled={disabled} onSend={onSend} />;
}

function OneByOne({ questions, disabled, onSend }: Props) {
  const [replies, setReplies] = useState(() => questions.map(start));
  const { text, changed, missing } = compose(questions, replies);
  const suggested = questions.every((question) => question.suggested);
  return (
    <form
      className="space-y-4"
      onSubmit={(event) => {
        event.preventDefault();
        onSend(text);
      }}
    >
      {suggested && <p className="text-mute">The suggested answers are already chosen. Change only what you disagree with.</p>}
      {questions.map((question, index) => (
        <QuestionField
          key={question.number}
          question={question}
          reply={replies[index]!}
          onChange={(reply) => setReplies(replies.map((old, at) => (at === index ? reply : old)))}
        />
      ))}
      {missing.length > 0 && <p role="status">Still to answer: {missing.join(", ")}.</p>}
      <Button type="submit" look="yours" disabled={disabled || missing.length > 0}>
        {changed === 0 && suggested ? "Accept all suggestions" : "Send answers"}
      </Button>
      {changed > 0 && suggested && <span className="ml-3 text-mute">{changed} changed</span>}
    </form>
  );
}
