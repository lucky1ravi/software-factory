import { useRef, type ReactNode } from "react";

import { useDecide } from "../../api/queries";
import type { Decision, Detail } from "../../api/types";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Markdown from "../../components/Markdown";
import AnswerForm from "./AnswerForm";
import Changes from "./Changes";
import GateForm from "./GateForm";
import MoreActions from "./MoreActions";
import ResumeForm from "./ResumeForm";
import TextForm from "./TextForm";

interface Props {
  id: string;
  detail: Detail;
  busy: boolean;
  /** What to read. At a gate, the buttons come after it. */
  children?: ReactNode;
}

export default function DecisionPanel({ id, detail, busy, children }: Props) {
  const decision = useRef<HTMLDivElement>(null);
  const decide = useDecide(id);
  const { actions, summary, question, seen } = detail;
  const send = (decision: Omit<Decision, "seen">) => decide.mutate({ ...decision, seen });
  const waits = decide.isPending || busy;
  const finished = summary.status === "done";
  const gate = actions.approve;
  const atGate = detail.steps.find((step) => step.kind === "gate" && step.state === "waiting");
  const fresh = detail.documents.filter((doc) => doc.new);
  const atYourGate = Boolean(gate && atGate);
  // With one field for each question, the questions aren't shown a second time.
  const oneByOne = actions.answer && detail.questions.length > 0;
  if (finished && !question && detail.notes.length === 0 && detail.open_points.length === 0) return <>{children}</>;
  const points = (
    <>
      {detail.open_points.length > 0 && (
        <div>
          <h3>Nobody decided these points yet</h3>
          <ul className="list-disc pl-5">
            {detail.open_points.map((point) => <li key={point}>{point}</li>)}
          </ul>
        </div>
      )}
      {detail.notes.length > 0 && (
        <div>
          <h3>Risks and things to check</h3>
          <ul className="list-disc pl-5">
            {detail.notes.map((note) => <li key={note}>{note}</li>)}
          </ul>
        </div>
      )}
    </>
  );
  const sent = (
    <>
      {busy && <p role="status">The factory is working on this run now.</p>}
      {decide.isSuccess && <p role="status" className="font-semibold">Sent. The factory picks it up in about a minute.</p>}
      <ErrorNote error={decide.error} />
    </>
  );
  const more = (
    <MoreActions canStop={actions.stop} canLimit={actions.limit} canChange={actions.change} limit={summary.limit_usd} disabled={decide.isPending} onSend={send} />
  );
  return (
    <>
      <div className="print:hidden">
        <Card title={finished ? "Worth knowing" : summary.needs_you ? "Your turn" : "Where it stands"}>
          <div className="space-y-4">
            {gate && atGate && (
              <p>
                <b>Gate {atGate.number}: {atGate.label}.</b> Your decision is needed.
              </p>
            )}
            {!finished && !question && !gate && <p>{summary.headline}.</p>}
            {question && !oneByOne && <Markdown text={question} />}
            {points}
            {atYourGate && detail.open_points.length === 0 && detail.notes.length === 0 && (
              <p>The agents reported no open points and no risks.</p>
            )}
            {gate && <Changes id={id} documents={fresh} />}
            {atYourGate && (
              <Button look="plain" onClick={() => decision.current?.scrollIntoView({ behavior: "smooth" })}>
                Go to the decision
              </Button>
            )}
            {!atYourGate && sent}
            {actions.answer && (
              <AnswerForm key={question} questions={detail.questions} disabled={waits} onSend={(text) => send({ command: "answer", text })} />
            )}
            {actions.again && summary.waiting === "plan" && (
              <div className="space-y-3">
                <p>You don't have to do anything. The run tries again by itself.</p>
                <Button disabled={waits} onClick={() => send({ command: "again", text: "" })}>Try now</Button>
              </div>
            )}
            {actions.again && summary.waiting !== "plan" && (
              <TextForm
                label="What should the agent do differently? You can leave this empty."
                button="Try again"
                disabled={waits}
                onSend={(text) => send({ command: "again", text })}
              />
            )}
            {actions.resume && (
              <ResumeForm needsApp={actions.needs_app_name} disabled={waits} onSend={(text) => send({ command: "resume", text })} />
            )}
            {!atYourGate && more}
          </div>
        </Card>
      </div>
      {children}
      {gate && atYourGate && (
        <div ref={decision} className="print:hidden">
          <Card title="Your decision">
            <div className="space-y-4">
              {sent}
              <GateForm key={seen} gate={gate} choices={actions.send_back_to} disabled={waits} onSend={send} />
              {more}
            </div>
          </Card>
        </div>
      )}
    </>
  );
}
