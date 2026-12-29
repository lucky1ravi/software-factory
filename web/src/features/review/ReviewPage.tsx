import { useEffect, useState, type ReactNode } from "react";

import { useRun, useSent } from "../../api/queries";
import { BUTTON, LOOKS } from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import Loading from "../../components/Loading";
import { runLink } from "../../router";
import Steps from "./Steps";
import Title from "./Title";

interface OnlyProps {
  id: string;
  title: string;
  about?: string;
  children?: ReactNode;
}

/** A page with one thing to say, and the ways on from there. */
function Only({ id, title, about, children }: OnlyProps) {
  return (
    <div className="px-4 py-8 sm:px-6 lg:px-8">
      <Title about={about}>{title}</Title>
      {children}
      <p className="mt-4 flex flex-wrap gap-3">
        <a href={runLink(id)} className={`${BUTTON} ${LOOKS.main}`}>Follow the request</a>
        <a href="#/" className={`${BUTTON} ${LOOKS.plain}`}>See what else needs you</a>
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
  const [sent, setSent] = useState("");
  // Sent a moment ago from another page, and the factory hasn't picked it up yet.
  const before = useSent(id, detail?.seen ?? "").some((command) => command === "approve" || command === "send-back");
  const name = detail ? `Review: ${detail.summary.title}` : "Review";
  useEffect(() => {
    document.title = `${name} - Software factory`;
  }, [name]);
  if (sent || before) {
    return <Only id={id} title={sent || "Your decision is sent"} about="The factory picks it up in about a minute." />;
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
