import { useDecide, useSent } from "../../api/queries";
import type { Decision, Detail } from "../../api/types";
import Button from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import Markdown from "../../components/Markdown";
import AnswerForm from "./AnswerForm";
import Changes from "./Changes";
import GateForm from "./GateForm";
import LeftOver from "./LeftOver";
import MoreActions from "./MoreActions";
import CreateAppForm from "./CreateAppForm";
import ResumeForm from "./ResumeForm";
import ReviewStart from "./ReviewStart";
import TextForm from "./TextForm";
import WhyWaiting from "./WhyWaiting";

interface Props {
  id: string;
  detail: Detail;
  busy: boolean;
}

/** What GitHub's tests of the app said. Bad news stands out. */
function AppTests({ result, text }: { result: string; text: string }) {
  if (result === "waiting" || result === "passed" || result === "none") {
    return <p className="text-mute">{text}</p>;
  }
  return <p className="rounded-lg border-l-4 border-l-attn bg-soft px-3 py-2 font-semibold">{text}</p>;
}

/** One list of points under its own heading, or nothing. */
function Points({ title, about, points }: { title: string; about?: string; points: string[] }) {
  if (points.length === 0) return null;
  return (
    <div>
      <h3>{title}</h3>
      {about && <p className="text-mute">{about}</p>}
      <ul className="list-disc pl-5">
        {points.map((point) => <li key={point}>{point}</li>)}
      </ul>
    </div>
  );
}

/** What the run asks of you, with its buttons at the top. */
export default function DecisionPanel({ id, detail, busy }: Props) {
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
  // Once an answer or a gate decision is sent, it can't be sent twice: the questions and the
  // gate's buttons go away, until the run has something new for you.
  const sentNow = useSent(id, seen);
  const answered = sentNow.includes("answer");
  const decided = sentNow.includes("approve") || sentNow.includes("send-back");
  // A check speaks to the agent. The person reads the plain words, and can open the rest.
  const exact = Boolean(detail.why) && summary.waiting === "decision";
  const lists = [detail.review.decisions, detail.targets, detail.assumptions, detail.notes, detail.open_points, detail.left_over];
  const nothingToSay = lists.every((list) => list.length === 0);
  // At a gate all of it is looked at in the review, one thing at a time.
  const inReview = summary.waiting === "gate" && !nothingToSay;
  if (finished && !question && nothingToSay) return null;
  const heading = finished ? "Worth knowing" : summary.needs_you ? "Your turn" : "Where it stands";
  const points = (
    <>
      <Points title="Still open" points={detail.open_points} />
      <Points title="Targets" about="What the product has to reach, and how each is measured." points={detail.targets} />
      <Points title="Assumptions" about="Nobody said these. Send the work back if one is wrong." points={detail.assumptions} />
      <Points title="Risks and things to check" points={detail.notes} />
      {detail.left_over.length > 0 && <LeftOver left={detail.left_over} finished={finished} title={summary.title} app={summary.app} />}
    </>
  );
  const sent = (
    <>
      {busy && <p role="status">The factory is working on this run now.</p>}
      {/* Only until the run moves on: the next decision has not been sent. */}
      {sentNow.length > 0 && (
        <p role="status" className="font-semibold">Sent. The factory picks it up in about a minute.</p>
      )}
      <ErrorNote error={decide.error} />
    </>
  );
  const more = (
    <MoreActions canStop={actions.stop} canLimit={actions.limit} canChange={actions.change} limit={summary.limit_usd} disabled={decide.isPending} onSend={send} />
  );
  // While an agent works, "Progress" says so. Here are only the things you can still do.
  const quiet = summary.status === "working" && !question && !gate && nothingToSay;
  if (quiet) {
    return (
      <section aria-label="Actions" className="space-y-3 rounded-xl border border-rule bg-sheet px-4 py-3 sm:px-5 print:hidden">
        {sent}
        {more}
      </section>
    );
  }
  return (
    <section
      aria-labelledby="decision"
      className={`rounded-xl border border-rule bg-sheet p-4 sm:p-5 print:hidden ${summary.needs_you ? "border-l-4 border-l-attn" : ""}`}
    >
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 id="decision">{atYourGate && atGate ? `Gate ${atGate.number}: ${atGate.label}` : heading}</h2>
            {atYourGate && !decided && (
              <p className="text-mute">Your decision is needed. {inReview ? "The review shows you one thing at a time." : "Check what is below, then approve or send back."}</p>
            )}
          </div>
          {gate && atYourGate && !decided && (
            <GateForm key={seen} gate={gate} choices={actions.send_back_to} disabled={waits} quiet={inReview} onSend={send} />
          )}
        </div>
        {sent}
        {detail.app_tests && <AppTests {...detail.app_tests} />}
        {!finished && !question && !gate && !detail.why && <p>{summary.headline}.</p>}
        {question && !oneByOne && !exact && !answered && <Markdown text={question} />}
        {detail.why && !finished && (
          <WhyWaiting why={detail.why} details={exact ? question : ""} />
        )}
        {/* Before the long lists: it is what a person came for. */}
        {actions.resume && !actions.create_app && (
          <ResumeForm needsApp={actions.needs_app_name} disabled={waits} onSend={(text) => send({ command: "resume", text })} />
        )}
        {inReview ? !decided && <ReviewStart id={id} detail={detail} /> : points}
        {atYourGate && nothingToSay && (
          <p>The agents reported no open points and no risks.</p>
        )}
        {gate && <Changes id={id} seen={seen} documents={fresh} />}
        {actions.answer && !answered && (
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
            label={
              summary.status === "stopped"
                ? "Or first tell the agent what to do differently"
                : `What should the agent do differently?${actions.advice_needed ? "" : " You can leave this empty."}`
            }
            required={actions.advice_needed}
            button={summary.status === "stopped" ? "Continue with this advice" : "Try again"}
            look={summary.status === "stopped" ? "plain" : "main"}
            disabled={waits}
            onSend={(text) => send({ command: "again", text })}
          />
        )}
        {actions.create_app && (
          <>
            <CreateAppForm disabled={waits} asked={detail.new_app} onCreate={(text) => send({ command: "new-app", text })} />
            <details>
              <summary className="cursor-pointer font-semibold">Use an app that is in the settings already</summary>
              <div className="mt-3">
                <ResumeForm needsApp disabled={waits} onSend={(text) => send({ command: "resume", text })} />
              </div>
            </details>
          </>
        )}
        {more}
      </div>
    </section>
  );
}
