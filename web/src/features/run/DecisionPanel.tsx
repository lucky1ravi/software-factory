import { useDecide } from "../../api/queries";
import type { Decision, Detail } from "../../api/types";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Markdown from "../../components/Markdown";
import AnswerForm from "./AnswerForm";
import GateForm from "./GateForm";
import MoreActions from "./MoreActions";
import ResumeForm from "./ResumeForm";
import TextForm from "./TextForm";

interface Props {
  id: string;
  detail: Detail;
  busy: boolean;
}

export default function DecisionPanel({ id, detail, busy }: Props) {
  const decide = useDecide(id);
  const { actions, summary, question, seen } = detail;
  const send = (decision: Omit<Decision, "seen">) => decide.mutate({ ...decision, seen });
  const waits = decide.isPending || busy;
  const finished = summary.status === "done";
  const gate = actions.approve;
  const atGate = detail.steps.find((step) => step.kind === "gate" && step.state === "waiting");
  if (finished && !question && detail.notes.length === 0 && detail.open_points.length === 0) return null;
  return (
    <Card title={finished ? "Worth knowing" : summary.needs_you ? "Your turn" : "Where it stands"}>
      <div className="space-y-4">
        {gate && atGate && (
          <p>
            <b>Gate {atGate.number}: {atGate.label}.</b> Read what is marked New, then decide.
          </p>
        )}
        {!finished && !question && !gate && <p>{summary.headline}.</p>}
        {question && <Markdown text={question} />}
        {detail.open_points.length > 0 && (
          <div>
            <h3>Nobody decided these points yet</h3>
            <ul className="list-disc pl-5">
              {detail.open_points.map((point) => <li key={point}>{point}</li>)}
            </ul>
          </div>
        )}
        {detail.notes.length > 0 && (
          <ul className="list-disc pl-5 text-mute">
            {detail.notes.map((note) => <li key={note}>{note}</li>)}
          </ul>
        )}
        {busy && <p role="status">The factory is working on this run now.</p>}
        {decide.isSuccess && <p role="status" className="font-semibold">Sent. The factory picks it up in about a minute.</p>}
        <ErrorNote error={decide.error} />
        {gate && (
          <GateForm key={seen} gate={gate} choices={actions.send_back_to} disabled={waits} onSend={send} />
        )}
        {actions.answer && <AnswerForm disabled={waits} onSend={(text) => send({ command: "answer", text })} />}
        {actions.again && (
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
        <MoreActions canStop={actions.stop} canLimit={actions.limit} canChange={actions.change} limit={summary.limit_usd} disabled={decide.isPending} onSend={send} />
      </div>
    </Card>
  );
}
