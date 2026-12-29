import { useEffect, useState, type ReactNode } from "react";

import { useHome, useRun, useSent } from "../../api/queries";
import { BUTTON, LOOKS } from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import Loading from "../../components/Loading";
import { reviewLink, runLink } from "../../router";
import Steps, { type Sent } from "./Steps";
import Title from "./Title";

interface OnlyProps {
  id: string;
  title: string;
  about?: string;
  /** Something is done, and not only nothing to do. */
  done?: boolean;
  children?: ReactNode;
}

/** A page with one thing to say, and the ways on from there. */
function Only({ id, title, about, done = false, children }: OnlyProps) {
  const next = useHome().data?.runs.find((run) => run.needs_you && run.id !== id);
  return (
    <div className="mx-auto grid min-h-screen max-w-xl content-center px-4 py-10">
      {done && <span aria-hidden="true" className="mb-4 grid size-12 place-items-center rounded-full bg-ok text-2xl font-semibold text-sheet">✓</span>}
      <Title about={about}>{title}</Title>
      {children}
      <p className="flex flex-wrap gap-3">
        {next && (
          <a href={next.waiting === "gate" ? reviewLink(next.id) : runLink(next.id)} className={`${BUTTON} ${LOOKS.main}`}>
            Next for you: {next.title}
          </a>
        )}
        <a href={runLink(id)} className={`${BUTTON} ${next ? LOOKS.plain : LOOKS.main}`}>Follow this request</a>
        <a href="#/" className={`${BUTTON} ${LOOKS.plain}`}>Go to Today</a>
      </p>
    </div>
  );
}

interface Props {
  id: string;
  step: number | null;
}

/** Everything to look at before a gate, one thing at a time. */
export default function ReviewPage({ id, step }: Props) {
  const run = useRun(id);
  const detail = run.data?.detail;
  const [sent, setSent] = useState<Sent | null>(null);
  // Sent a moment ago from another page, and the factory hasn't picked it up yet.
  const before = useSent(id, detail?.seen ?? "").some((command) => command === "approve" || command === "send-back");
  const name = detail ? `Review: ${detail.summary.title}` : "Review";
  useEffect(() => {
    document.title = `${name} - Software factory`;
  }, [name]);
  if (sent || before) {
    return <Only id={id} done title={sent?.title ?? "Your decision is sent"} about={sent?.about ?? "The factory picks it up in about a minute."} />;
  }
  if (!run.data || !detail) {
    if (!run.error) return <Loading error={null} />;
    return <Only id={id} title="This review can't be shown"><ErrorNote error={run.error} /></Only>;
  }
  if (detail.summary.waiting !== "gate" || !run.data.current) {
    return <Only id={id} title="Nothing to review now" about="This request doesn't wait at a gate." />;
  }
  // What was chosen counts only for what was seen, so a run that moved on starts again.
  return <Steps key={detail.seen} id={id} detail={detail} busy={run.data.busy} step={step} onSent={setSent} />;
}
