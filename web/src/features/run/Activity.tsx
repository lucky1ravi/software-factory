import { useState } from "react";

import type { Detail, Message, RunDocument } from "../../api/types";
import Card from "../../components/Card";
import Markdown from "../../components/Markdown";
import { activity, clock, day, type Entry, type Who } from "./activity";
import { inApp } from "./inApp";

interface Props {
  id: string;
  messages: Message[];
  log: Detail["log"];
  documents: RunDocument[];
  /** Whether the run waits for a person. Its newest entry says so. */
  needsYou: boolean;
}

/** A long run has dozens of entries. These show at first. */
const SHOWN = 10;

const FILTERS: { label: string; who: Who | null }[] = [
  { label: "All", who: null },
  { label: "Agents", who: "agent" },
  { label: "People", who: "person" },
];

export default function Activity({ id, messages, log, documents, needsYou }: Props) {
  const [only, setOnly] = useState<Who | null>(null);
  const [openAll, setOpenAll] = useState(false);
  const [showAll, setShowAll] = useState(false);
  const entries = activity(messages, log);
  if (entries.length === 0) return null;
  const chosen = entries.filter((entry) => !only || entry.who === only);
  const shown = showAll ? chosen : chosen.slice(0, SHOWN);
  const link = inApp(id, documents);
  return (
    <Card title="Activity">
      <div className="mb-4 flex flex-wrap items-center gap-1 text-sm">
        {FILTERS.map((filter) => (
          <button
            key={filter.label}
            type="button"
            aria-pressed={only === filter.who}
            onClick={() => setOnly(filter.who)}
            className="min-h-9 rounded-full border-[1.5px] border-rule px-3 font-semibold aria-pressed:border-ink aria-pressed:bg-ink aria-pressed:text-ground"
          >
            {filter.label}
          </button>
        ))}
        <button type="button" onClick={() => setOpenAll(!openAll)} className="ml-auto min-h-9 px-1 font-semibold underline underline-offset-4">
          {openAll ? "Close all" : "Open all"}
        </button>
      </div>
      {shown.length === 0 && <p className="text-mute">Nothing of this kind yet.</p>}
      <ol>
        {shown.map((entry, index) => {
          const newDay = index === 0 || day(entry.at) !== day(shown[index - 1]!.at);
          return (
            <li key={entry.key}>
              {newDay && <p className="mb-2 text-sm font-semibold text-mute">{day(entry.at)}</p>}
              <Row entry={entry} open={openAll} now={needsYou && entry === entries[0]} last={index === shown.length - 1} link={link} />
            </li>
          );
        })}
      </ol>
      {chosen.length > SHOWN && (
        <button type="button" onClick={() => setShowAll(!showAll)} className="mt-3 min-h-9 font-semibold text-mute underline underline-offset-4">
          {showAll ? "Show fewer" : `Show ${chosen.length - SHOWN} earlier`}
        </button>
      )}
    </Card>
  );
}

interface RowProps {
  entry: Entry;
  open: boolean;
  now: boolean;
  last: boolean;
  link: (href: string) => string | null;
}

function Row({ entry, open, now, last, link }: RowProps) {
  const more = Boolean(entry.body) || entry.record.length > 0;
  const mark = now ? "bg-pink text-pinkink" : entry.problem ? "bg-warnsoft text-warn" : entry.who === "person" ? "bg-ink text-ground" : "bg-soft";
  const head = (
    <>
      <span aria-hidden="true" className={`grid size-7 shrink-0 place-items-center rounded-full text-sm font-semibold ${mark}`}>
        {entry.number ?? (entry.problem ? "!" : entry.who === "person" ? entry.name.charAt(0).toUpperCase() : "F")}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block leading-snug">
          <b>{entry.name}</b> {entry.action}
        </span>
        {entry.preview && <span className="block truncate text-sm text-mute group-open:hidden">{entry.preview}</span>}
      </span>
      <time dateTime={entry.at} className="shrink-0 text-sm text-mute">{clock(entry.at)}</time>
    </>
  );
  return (
    <div className="relative pb-3">
      {/* The line that joins one mark to the next. */}
      {!last && <span aria-hidden="true" className="absolute bottom-0 left-[13px] top-7 w-0.5 bg-rule" />}
      {more ? (
        <details open={open} className="group">
          <summary className="flex list-none items-start gap-3 rounded-lg hover:bg-soft [&::-webkit-details-marker]:hidden">
            {head}
            <span aria-hidden="true" className="shrink-0 text-mute transition-transform group-open:rotate-90">›</span>
          </summary>
          <div className="log-body ml-10 mt-2 max-h-96 overflow-auto rounded-xl bg-soft p-3">
            {entry.body && <Markdown text={entry.body} inApp={link} />}
            {entry.record.length > 0 && (
              <ul className={`text-sm text-mute ${entry.body ? "mt-3 border-t border-rule pt-2" : ""}`}>
                {entry.record.map((line, index) => <li key={index}>{line}</li>)}
              </ul>
            )}
          </div>
        </details>
      ) : (
        <div className="flex items-start gap-3 pr-4">{head}</div>
      )}
    </div>
  );
}
