import { useRun } from "../../api/queries";
import Band from "../../components/Band";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import { usd } from "../../format";
import DecisionPanel from "./DecisionPanel";
import Documents from "./Documents";
import DocumentView from "./DocumentView";
import FeedbackForm from "./FeedbackForm";
import History from "./History";
import Messages from "./Messages";
import StepRail from "./StepRail";
import { startFile } from "./startFile";

interface Props {
  id: string;
  file: string | null;
}

export default function RunPage({ id, file }: Props) {
  const run = useRun(id);
  if (!run.data) return <Loading error={run.error} />;
  const { detail, messages, busy, current } = run.data;
  const { summary } = detail;
  const open = file ?? startFile(detail.documents);
  return (
    <>
      <Band title={summary.title} note={`${summary.headline}${summary.app ? `. App: ${summary.app}` : ""}`}>
        <p className="mt-2 text-onmute">
          <b className="text-on">{usd(summary.spent_usd)}</b> used of {usd(summary.limit_usd)}
          <span className="ml-6">
            <b className="text-on">{Math.round(detail.minutes_used)} min</b> of agent time
          </span>
        </p>
        <StepRail steps={detail.steps} />
      </Band>
      <div className="mx-auto grid max-w-6xl items-start gap-5 px-4 py-6 lg:grid-cols-[minmax(0,1fr)_20rem]">
        <div className="min-w-0 space-y-5">
          {run.error && <p role="status" className="text-warn">Not fresh: {run.error.message}</p>}
          {current ? (
            <DecisionPanel id={id} detail={detail} busy={busy} />
          ) : (
            <Card><p>A newer run exists for this request, so this one takes no decisions.</p></Card>
          )}
          <Documents id={id} documents={detail.documents} open={open} />
          {open && <DocumentView id={id} name={open} documents={detail.documents} seen={detail.seen} />}
        </div>
        <aside className="min-w-0 space-y-5">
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
          <Messages id={id} messages={messages} documents={detail.documents} />
          {current && detail.feedback && detail.agents.length > 0 && (
            <FeedbackForm id={id} agents={detail.agents} />
          )}
          <History log={detail.log} />
        </aside>
      </div>
    </>
  );
}
