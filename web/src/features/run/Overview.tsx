import { useState } from "react";

import { useNow } from "../../api/queries";
import type { RunView } from "../../api/types";
import Button, { IconButton } from "../../components/Button";
import Card from "../../components/Card";
import Icon from "../../components/Icon";
import { many } from "../../format";
import { rulesOf } from "../review/picked";
import Activity from "./Activity";
import DecisionPanel from "./DecisionPanel";
import DesignDocumentsCard from "./DesignDocumentsCard";
import LookUp from "./LookUp";
import type { More } from "./MoreActions";
import Progress from "./Progress";
import PrototypeCard from "./PrototypeCard";
import RunHeader from "./RunHeader";
import ScreensCard from "./ScreensCard";

/** What is known by now, as one line. The long lists open beside the page. */
function Settled({ detail }: Pick<RunView, "detail">) {
  const [open, setOpen] = useState(false);
  const { targets, faults } = detail.review;
  const { points, rules } = rulesOf(detail.review);
  const all = [
    [targets.length, many(targets.length, "number")],
    [points + rules, many(points + rules, "small rule")],
    [faults.length, many(faults.length, "known fault")],
  ] as const;
  const words = all.filter(([count]) => count > 0).map(([, text]) => text);
  if (words.length === 0) return null;
  return (
    <>
      <Card
        title="What is settled so far"
        about={`${words.join(", ")}. You don't have to read them. Look up what you want to know.`}
        tools={<Button look="plain" onClick={() => setOpen(true)}><Icon name="search" size={18} /> Look something up</Button>}
      />
      {open && <LookUp detail={detail} onClose={() => setOpen(false)} />}
    </>
  );
}

interface Props {
  view: RunView;
  /** The last try to read it failed, so it may be old. */
  error: Error | null;
  /** The activity stands beside it, where there is room. */
  activity: boolean;
  onHideActivity: () => void;
  onMore: (what: More) => void;
}

/** One request at a glance: what it needs from you, where it is, and what came of it. */
export default function Overview({ view, error, activity, onHideActivity, onMore }: Props) {
  const { detail, messages, busy, current } = view;
  const { documents, seen } = detail;
  const shown = useNow().ofDetail(detail);
  const { id, title, needs_you } = detail.summary;
  const pulls = Object.entries(detail.pulls);
  const progress = <Progress detail={shown} />;
  return (
    <div className="flex items-start gap-5 px-4 py-5 sm:px-5 lg:px-6">
      <div className="min-w-0 flex-1 space-y-4">
        {error && <p role="status" className="text-warn">Not fresh: {error.message}</p>}
        <RunHeader detail={shown} />
        {/* What needs you comes first, and stays there until the factory picks up what you sent. */}
        {!needs_you && progress}
        {current ? <DecisionPanel id={id} detail={detail} busy={busy} onMore={onMore} /> : <Card><p>A newer run exists for this request, so this one takes no decisions.</p></Card>}
        {needs_you && progress}
        {current && <DesignDocumentsCard detail={detail} busy={busy} />}
        <PrototypeCard id={id} documents={documents} seen={seen} />
        <ScreensCard id={id} documents={documents} part={detail.part} title={title} seen={seen} />
        <Settled detail={detail} />
        {pulls.length > 0 && (
          <Card title="Code changes">
            <ul className="flex flex-wrap gap-x-6 gap-y-1">
              {pulls.map(([name, url]) => (
                <li key={name}>
                  <a href={url} target="_blank" rel="noreferrer noopener" className="link inline-flex items-center gap-1.5">
                    Pull request for {name} <Icon name="outside" size={16} />
                    <span className="sr-only">(opens in a new tab)</span>
                  </a>
                </li>
              ))}
            </ul>
          </Card>
        )}
      </div>
      {activity && (
        <aside aria-labelledby="activity" className="step-on sticky top-[calc(var(--bar)+var(--tabs)+1.25rem)] hidden max-h-[calc(100dvh-var(--bar)-var(--tabs)-2.5rem)] w-96 shrink-0 flex-col rounded-xl border border-rule bg-sheet shadow-card @min-[72rem]/main:flex">
          <header className="flex items-center justify-between gap-2 border-b border-rule py-2 pr-2 pl-5">
            <h2 id="activity">Activity</h2>
            <IconButton icon="foldRight" label="Hide the activity" onClick={onHideActivity} />
          </header>
          <div className="min-h-0 overflow-y-auto p-4 [scrollbar-width:thin]">
            <Activity id={id} messages={messages} log={detail.log} documents={documents} needsYou={shown.summary.needs_you} />
          </div>
        </aside>
      )}
    </div>
  );
}
