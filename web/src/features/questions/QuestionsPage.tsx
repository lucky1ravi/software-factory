import { useEffect, useState } from "react";

import { useDecide } from "../../api/queries";
import type { Detail, Question } from "../../api/types";
import Button from "../../components/Button";
import Icon from "../../components/Icon";
import Markdown from "../../components/Markdown";
import { useTitle } from "../../components/useTitle";
import { many } from "../../format";
import { questionsLink } from "../../router";
import { afterAnswer } from "../flow/coming";
import Flow, { type Stop } from "../flow/Flow";
import Sent from "../flow/Sent";
import Title from "../flow/Title";
import { useChoices, useForget } from "../flow/useChoices";
import { useEnd, type End } from "../flow/useEnd";
import LookUp from "../run/LookUp";
import TextForm from "../run/TextForm";
import { answerTo, compose, optionsOf, OWN, pick, start, type Reply } from "./answers";
import CheckStep from "./CheckStep";
import QuestionStep from "./QuestionStep";

/** Where this device keeps the answers that aren't sent yet. */
export const answersOf = (id: string) => `answers:${id}`;

interface Answers {
  step: number;
  /** The places of the questions that were on the screen. */
  seen: number[];
  replies: Reply[];
}

const begin = (questions: Question[]) => (): Answers => ({ step: 0, seen: [], replies: questions.map(start) });

interface Props {
  detail: Detail;
  /** An agent works on this run now. */
  busy: boolean;
  /** Which question the address names. Without one, it goes on where the person stopped. */
  step: number | null;
}

/** What an agent wants to know, one question at a time. */
export default function QuestionsPage({ detail, busy, step }: Props) {
  const { summary, questions, question, actions } = detail;
  const { id } = summary;
  const end: End = { kind: "answer", title: "Your answers are sent", about: "The factory picks them up in about a minute.", coming: afterAnswer(detail) };
  const { over, waits, finish } = useEnd(detail, "answer", () => end);
  const decide = useDecide(summary);
  useForget(answersOf(id), !waits);
  useTitle(`Questions: ${summary.title}`);
  if (over) return <Sent id={id} {...over} />;
  if (!waits) return <Sent id={id} title="No questions now" about="This request doesn't wait for an answer." />;
  const send = (text: string) => decide.mutate({ command: "answer", text, seen: detail.seen }, { onSuccess: () => finish(end) });
  const sending = { waits: busy || decide.isPending, error: decide.error, onSend: send };
  if (questions.length > 0) return <Questions key={summary.since} detail={detail} step={step} busy={busy} {...sending} />;
  // Words that aren't a list of questions are shown as they are, with one field.
  return (
    <Flow label="Questions" head={null} stops={[{ label: "Your answer", href: questionsLink(id, 0), state: "open" }]} now={0} where="One question" error={decide.error}>
      <Title>{asker(detail)} asks</Title>
      <div className="max-w-3xl space-y-5">
        <Markdown text={question} />
        {actions.answer && <TextForm label="Your answer" button="Send answer" required disabled={sending.waits} onSend={send} />}
      </div>
    </Flow>
  );
}

/** Who wants to know it. */
export const asker = ({ steps }: Detail) => {
  const here = steps.find((one) => one.state === "waiting" && one.kind === "agent");
  return here ? `The ${here.label}` : "The factory";
};

interface QuestionsProps extends Props {
  waits: boolean;
  error: Error | null;
  onSend: (text: string) => void;
}

function Questions({ detail, busy, step, waits, error, onSend }: QuestionsProps) {
  const { summary, questions, actions } = detail;
  const { id } = summary;
  const { picked, change, visit } = useChoices(answersOf(id), summary.since ?? "", begin(questions));
  const [looking, setLooking] = useState(false);
  const { replies, seen } = picked;
  const last = questions.length;
  const now = Math.min(step ?? picked.step, last);
  const { text, changed, missing } = compose(questions, replies);
  useEffect(() => visit(now), [now]);

  const question = questions[now];
  const reply = replies[now];
  const say = (next: Reply) => change({ replies: replies.map((old, at) => (at === now ? next : old)) });
  const options = question ? optionsOf(question) : [];
  const choose = (at: number) => question && reply && say(pick(question, reply, options[at]?.value ?? OWN));
  const stops = questions.map((one, at): Stop => {
    const answer = answerTo(one, replies[at]!);
    return { label: one.question, href: questionsLink(id, at), state: answer ? "changed" : answer === null && seen.includes(at) ? "done" : "open" };
  });
  const later = Boolean(question && reply && answerTo(question, reply) === "");
  return (
    <>
      <Flow
        label="Questions"
        head={
          <>
            <p className="font-semibold">{many(last, "question")}</p>
            <p className="text-sm text-mute">{asker(detail)} needs your answers to go on.</p>
          </>
        }
        stops={[...stops, { label: "Check and send", href: questionsLink(id, last), state: "open" }]}
        now={now}
        where={question ? `Question ${now + 1} of ${last}` : "Check and send"}
        tools={
          <Button look="quiet" onClick={() => setLooking(true)}>
            <Icon name="search" size={18} />
            <span className="max-sm:sr-only">Look something up</span>
          </Button>
        }
        next={later ? "Answer later" : now === last - 1 ? "Check your answers" : "Next question"}
        later={later}
        choices={question ? options.length + 1 : 0}
        onChoose={choose}
        error={error}
        action={
          !question && actions.answer && (
            <>
              {busy && <span role="status" className="text-sm">The factory is working on this request now.</span>}
              <Button disabled={waits || missing > 0} onClick={() => onSend(text)}>
                <Icon name="send" size={18} />
                {changed === 0 && missing === 0 ? "Accept all suggestions" : `Send ${many(last, "answer")}`}
              </Button>
            </>
          )
        }
      >
        {question && reply ? (
          <QuestionStep question={question} reply={reply} first={now === 0} onChoose={choose} onWrite={(own) => say({ ...reply, own })} />
        ) : (
          <CheckStep id={id} questions={questions} replies={replies} seen={seen} can={actions.answer} />
        )}
      </Flow>
      {looking && <LookUp detail={detail} onClose={() => setLooking(false)} />}
    </>
  );
}
