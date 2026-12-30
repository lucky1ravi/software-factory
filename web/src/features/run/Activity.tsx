import { useState } from "react";

import type { Detail, Message, RunDocument } from "../../api/types";
import { Pills } from "../../components/Pills";
import Markdown from "../../components/Markdown";
import { activity, clock, day, type Entry, type Who } from "./history";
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

const FILTERS: { label: string; value: Who | "" }[] = [
  { label: "All", value: "" },
  { label: "Agents", value: "agent" },
  { label: "People", value: "person" },
];

/** What happened in a run, newest first. */
export default function Activity({ id, messages, log, documents, needsYou }: Props) {
  const [only, setOnly] = useState<Who | "">("");
  const [openAll, setOpenAll] = useState(false);
  const [showAll, setShowAll] = useState(false);
  const entries = activity(messages, log);
  if (entries.length === 0) return <p className="text-mute">Nothing has happened yet.</p>;
  const chosen = entries.filter((entry) => !only || entry.who === only);
  const shown = showAll ? chosen : chosen.slice(0, SHOWN);
  const link = inApp(id, documents);
  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <Pills label="Show" options={FILTERS} value={only} onPick={setOnly} />
        <button type="button" onClick={() => setOpenAll(!openAll)} className="link min-h-9 px-1 text-sm">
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
        <button type="button" onClick={() => setShowAll(!showAll)} className="link mt-3 min-h-9 text-sm">
          {showAll ? "Show fewer" : `Show ${chosen.length - SHOWN} earlier`}
        </button>
      )}
    </div>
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
  const mark = now ? "bg-attn text-attnink" : entry.problem ? "bg-warnsoft text-warn" : entry.who === "person" ? "bg-chosen text-primary" : "bg-soft text-mute";
  const head = (
    <>
      <span aria-hidden="true" className={`grid size-7 shrink-0 place-items-center rounded-full text-sm font-semibold ${mark}`}>
        {entry.number ?? (entry.problem ? "!" : entry.who === "person" ? entry.name.charAt(0).toUpperCase() : "F")}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block leading-snug">
          <b className="font-semibold">{entry.name}</b> {entry.action}
        </span>
        {entry.preview && <span className="block truncate text-sm text-mute group-open:hidden">{entry.preview}</span>}
      </span>
      <time dateTime={entry.at} className="shrink-0 text-sm text-mute">{clock(entry.at)}</time>
    </>
  );
  return (
    <div className="relative pb-3">
      {/* The line that joins one mark to the next. */}
      {!last && <span aria-hidden="true" className="absolute top-7 bottom-0 left-[13px] w-0.5 bg-rule" />}
      {more ? (
        <details open={open} className="group">
          <summary className="bare -m-1 flex items-start gap-3 rounded-lg p-1 hover:bg-soft">{head}</summary>
          <div className="log-body mt-2 ml-10 max-h-96 overflow-auto rounded-xl bg-soft p-3">
            {entry.body && <Markdown text={entry.body} inApp={link} />}
            {entry.record.length > 0 && (
              <ul className={`text-sm text-mute ${entry.body ? "mt-3 border-t border-rule pt-2" : ""}`}>
                {entry.record.map((line, index) => <li key={index}>{line}</li>)}
              </ul>
            )}
          </div>
        </details>
      ) : (
        <div className="flex items-start gap-3">{head}</div>
      )}
    </div>
  );
}
