import type { ReactNode } from "react";

import { useDecide, useNow } from "../../api/queries";
import type { Decision, Detail } from "../../api/types";
import Button, { BUTTON, LOOKS } from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Icon from "../../components/Icon";
import Markdown from "../../components/Markdown";
import Sure from "../../components/Sure";
import Tag from "../../components/Tag";
import { many } from "../../format";
import { questionsLink, reviewLink } from "../../router";
import { Onward } from "../flow/Sent";
import { isStarted } from "../flow/useChoices";
import { answersOf, asker } from "../questions/QuestionsPage";
import { reviewOf } from "../review/ReviewPage";
import WhyAgain from "../review/WhyAgain";
import AppTests from "./AppTests";
import Changes from "./Changes";
import CreateAppForm from "./CreateAppForm";
import GateForm from "./GateForm";
import LeftOver from "./LeftOver";
import type { More } from "./MoreActions";
import ResumeForm from "./ResumeForm";
import ReviewStart from "./ReviewStart";
import TextForm from "./TextForm";
import WhyWaiting from "./WhyWaiting";

interface Props {
  id: string;
  detail: Detail;
  busy: boolean;
  /** Opens one of the things that are done now and then. */
  onMore: (what: More) => void;
}

interface TurnProps extends Props {
  /** A decision is on its way, or an agent works on it. */
  waits: boolean;
  onSend: (decision: Omit<Decision, "seen">) => void;
}

const big = `${BUTTON} ${LOOKS.main} px-5`;

/** The way to the questions, and a short way for somebody who agrees with all suggestions. */
function Answer({ id, detail, waits, onSend }: TurnProps) {
  const { questions, question, actions, summary } = detail;
  if (questions.length === 0) {
    return (
      <>
        <Markdown text={question} />
        {actions.answer && <TextForm label="Your answer" button="Send answer" required disabled={waits} onSend={(text) => onSend({ command: "answer", text })} />}
      </>
    );
  }
  const started = isStarted(answersOf(id), summary.since);
  const all = many(questions.length, "suggestion");
  return (
    <>
      <p className="max-w-[70ch] text-mute">The first one: {questions[0]!.question}</p>
      <div className="flex flex-wrap items-start gap-2.5">
        <a href={questionsLink(id)} className={big}>
          {started ? "Go on with the questions" : actions.answer ? "Answer the questions" : "Look at the questions"}
          <Icon name="forward" size={18} />
        </a>
        {/* Somebody who began has their own answers, and those must not get lost. */}
        {actions.answer && !started && questions.every((one) => one.suggested) && (
          <Sure label={`Accept all ${all}`} then={`Then the agents go on with their ${all}. You can look at them first.`} yes="Yes, accept them all" disabled={waits} onYes={() => onSend({ command: "answer", text: "ok" })} />
        )}
      </div>
    </>
  );
}

/** What the review holds, and the decision itself for somebody who knows it already. */
function Gate({ id, detail, waits, onSend, onMore }: TurnProps) {
  const { actions, summary, review, seen, question, app_tests } = detail;
  const fresh = detail.documents.filter((doc) => doc.new);
  const nothing = Object.values(review).every((list) => list.length === 0);
  const started = isStarted(reviewOf(id), summary.since);
  const start = !nothing && (
    <a href={reviewLink(id)} className={big}>
      {started ? "Go on with the review" : "Start the review"}
      <Icon name="forward" size={18} />
    </a>
  );
  return (
    <>
      <WhyAgain text={question} />
      {app_tests && <AppTests {...app_tests} />}
      {nothing && <p>The agents reported no open points and no risks.</p>}
      {actions.approve ? <GateForm key={seen} gate={actions.approve} choices={actions.send_back_to} disabled={waits} review={start || undefined} onSend={onSend} /> : start}
      {!nothing && <ReviewStart id={id} detail={detail} />}
      <Changes id={id} seen={seen} documents={fresh} />
      {detail.why && <WhyWaiting why={detail.why} details="" onMore={onMore} />}
    </>
  );
}

/** A run that stopped, or that lacks something: what happened, and what can be done. */
function GoOn({ detail, waits, onSend, onMore }: TurnProps) {
  const { actions, summary, question, why } = detail;
  const stopped = summary.status === "stopped";
  // A check speaks to the agent. The person reads the plain words, and can open the rest.
  const exact = Boolean(why) && summary.waiting === "decision";
  const resume = (needsApp: boolean) => <ResumeForm needsApp={needsApp} disabled={waits} onSend={(text) => onSend({ command: "resume", text })} />;
  return (
    <>
      {question && !exact && <Markdown text={question} />}
      {why ? <WhyWaiting why={why} details={exact ? question : ""} onMore={onMore} /> : !question && <p>{summary.headline}.</p>}
      {actions.resume && !actions.create_app && resume(actions.needs_app_name)}
      {actions.again && summary.waiting === "plan" && (
        <div className="space-y-3">
          <p>You don't have to do anything. The run tries again by itself.</p>
          <Button disabled={waits} onClick={() => onSend({ command: "again", text: "" })}>Try now</Button>
        </div>
      )}
      {actions.again && summary.waiting !== "plan" && (
        <TextForm
          label={stopped ? "Or first tell the agent what to do differently" : `What should the agent do differently?${actions.advice_needed ? "" : " You can leave this empty."}`}
          required={actions.advice_needed}
          button={stopped ? "Continue with this advice" : "Try again"}
          look={stopped ? "plain" : "main"}
          disabled={waits}
          onSend={(text) => onSend({ command: "again", text })}
        />
      )}
      {actions.create_app && (
        <>
          <CreateAppForm disabled={waits} asked={detail.new_app} onCreate={(text) => onSend({ command: "new-app", text })} />
          <details>
            <summary className="font-semibold">Use an app that is in the settings already</summary>
            <div className="mt-3">{resume(true)}</div>
          </details>
        </>
      )}
    </>
  );
}

/** What the run asks of you, and nothing else. */
export default function DecisionPanel({ id, detail, busy, onMore }: Props) {
  const { summary, seen, question, why, left_over } = detail;
  const decide = useDecide(summary);
  const sent = useNow().sentOf(summary, seen) !== null;
  const gate = detail.steps.find((step) => step.kind === "gate" && step.state === "waiting");
  const atGate = summary.waiting === "gate" && gate;
  const asked = summary.waiting === "answer";
  const status = (
    <>
      {busy && <p role="status" className="text-mute">The factory is working on this request now.</p>}
      {sent && <p role="status" className="font-semibold">Sent. The factory picks it up in about a minute.</p>}
      <ErrorNote error={decide.error} />
    </>
  );
  const card = (title: string, about: string, inside: ReactNode) => (
    <Card title={sent ? "Your part is done" : title} about={sent ? "" : about} tag={summary.needs_you && !sent && <Tag tone="attn">Your turn</Tag>}>
      <div className="space-y-4">
        {status}
        {/* Once it is sent, it can't be sent twice. The run soon has something new. */}
        {sent ? <Onward id={id} /> : inside}
      </div>
    </Card>
  );
  if (summary.status === "done") {
    if (left_over.length === 0) return null;
    return card("Worth knowing", "", <LeftOver left={left_over} finished title={summary.title} app={summary.app} />);
  }
  // While an agent works, "Progress" says so.
  if (summary.status !== "stopped" && !summary.waiting && !question && !why) return sent || decide.error ? <div className="space-y-3">{status}</div> : null;
  const turn: TurnProps = {
    id, detail, busy, onMore,
    waits: decide.isPending || busy,
    onSend: (decision) => decide.mutate({ ...decision, seen }),
  };
  if (atGate) return card(`Gate ${gate.number}: ${gate.label}`, "The review shows you one thing at a time. At its end, you approve or send the work back.", <Gate {...turn} />);
  if (asked) {
    const count = detail.questions.length;
    const about = count > 0 ? "It needs your answers to go on. Where it suggests one, you only change what you disagree with." : "";
    return card(count > 0 ? `${asker(detail)} has ${many(count, "question")} for you` : `${asker(detail)} asks`, about, <Answer {...turn} />);
  }
  return card(summary.needs_you ? "It needs your decision" : "Where it stands", "", <GoOn {...turn} />);
}
