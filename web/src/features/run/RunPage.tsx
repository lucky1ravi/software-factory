import { useRun } from "../../api/queries";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Band from "../../components/Band";
import ErrorNote from "../../components/ErrorNote";
import Loading from "../../components/Loading";
import Activity from "./Activity";
import DecisionPanel from "./DecisionPanel";
import Documents from "./Documents";
import FeedbackForm from "./FeedbackForm";
import Progress from "./Progress";
import PrototypeCard from "./PrototypeCard";
import ScreensCard from "./ScreensCard";
import RunHeader from "./RunHeader";

interface Props {
  id: string;
  file: string | null;
}

function NoRun({ error }: { error: Error }) {
  return (
    <>
      <Band title="This run can't be shown" />
      <Body>
        <ErrorNote error={error} />
        <p>
          <a href="#/" className="font-semibold underline underline-offset-4">Go to Today</a>
        </p>
      </Body>
    </>
  );
}

export default function RunPage({ id, file }: Props) {
  const run = useRun(id);
  if (!run.data && run.error) return <NoRun error={run.error} />;
  if (!run.data) return <Loading error={null} />;
  const { detail, messages, busy, current } = run.data;
  const { summary } = detail;
  // What needs you comes first. Otherwise it is what happens now.
  const progress = <div className="print:hidden"><Progress detail={detail} /></div>;
  return (
    <>
      <div className="print:hidden">
        <RunHeader detail={detail} />
      </div>
      {/* On paper there is only the open document. */}
      <div className="grid items-start gap-4 px-4 sm:px-6 lg:px-8 py-4 lg:grid-cols-[minmax(0,1fr)_22rem] xl:grid-cols-[minmax(0,1fr)_28rem] 2xl:grid-cols-[minmax(0,1fr)_34rem] print:block print:p-0">
        <div className="min-w-0 space-y-4">
          {run.error && <p role="status" className="text-warn print:hidden">Not fresh: {run.error.message}</p>}
          {!summary.needs_you && progress}
          {current ? (
            <DecisionPanel id={id} detail={detail} busy={busy} />
          ) : (
            <div className="print:hidden">
              <Card><p>A newer run exists for this request, so this one takes no decisions.</p></Card>
            </div>
          )}
          {summary.needs_you && progress}
          <ScreensCard id={id} documents={detail.documents} part={detail.part} title={summary.title} seen={detail.seen} />
          <PrototypeCard id={id} documents={detail.documents} seen={detail.seen} />
          <Documents id={id} documents={detail.documents} file={file} seen={detail.seen} />
        </div>
        <aside className="min-w-0 space-y-4 lg:sticky lg:top-4 lg:max-h-[calc(100vh-2rem)] lg:overflow-y-auto print:hidden">
          {Object.keys(detail.pulls).length > 0 && (
            <Card title="Code changes">
              <ul className="space-y-1">
                {Object.entries(detail.pulls).map(([name, url]) => (
                  <li key={name}>
                    <a href={url} target="_blank" rel="noreferrer noopener" className="font-semibold underline">
                      Pull request for {name}
                    </a>
                  </li>
                ))}
              </ul>
            </Card>
          )}
          <Activity id={id} messages={messages} log={detail.log} documents={detail.documents} needsYou={summary.needs_you} />
          {current && detail.feedback && detail.agents.length > 0 && (
            <FeedbackForm id={id} agents={detail.agents} />
          )}
        </aside>
      </div>
    </>
  );
}
