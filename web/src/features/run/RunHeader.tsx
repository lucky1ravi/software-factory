import type { ReactNode } from "react";

import type { Detail, Summary } from "../../api/types";
import type { IconName } from "../../components/Icon";
import Tag, { type Tone } from "../../components/Tag";
import Track from "../../components/Track";
import { useTitle } from "../../components/useTitle";
import { usd, when } from "../../format";

function state(summary: Summary): { word: string; tone: Tone; icon?: IconName } {
  if (summary.needs_you) return { word: "Needs you", tone: "attn" };
  if (summary.status === "done") return { word: "Finished", tone: "ok", icon: "check" };
  if (summary.status === "stopped") return { word: "Stopped", tone: "warn", icon: "stop" };
  return { word: "Under way", tone: "info", icon: "activity" };
}

/** Which request this is, how far it got and what it costs. */
export default function RunHeader({ detail }: { detail: Detail }) {
  const { summary } = detail;
  const { word, tone, icon } = state(summary);
  useTitle(summary.title);
  const facts: [string, ReactNode][] = [
    ["Money used", <><b className="font-semibold text-ink">{usd(summary.spent_usd - summary.held_usd)}</b> of {usd(summary.limit_usd)}</>],
    ["Agent time", <b className="font-semibold text-ink">{Math.round(detail.minutes_used)} min</b>],
    ["Sent", `${when(summary.started_at)}, by ${summary.started_by}`],
  ];
  if (summary.app) facts.unshift(["App", <b className="font-semibold text-ink">{summary.app}</b>]);
  return (
    <header className="rounded-xl border border-rule bg-sheet shadow-card">
      <div className="p-4 sm:p-5">
        <p className="mb-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-mute">
          <Tag tone={tone} icon={icon}>{word}</Tag>
          Request {summary.issue}
        </p>
        <h1 className="first-letter:uppercase">{summary.title}</h1>
        <p className="mt-0.5 text-mute">
          <span className={summary.needs_you ? "font-medium text-ink" : ""}>{summary.headline}</span>
          {summary.since && `, ${when(summary.since)}`}
        </p>
        <div className="mt-4"><Track marks={detail.steps} /></div>
      </div>
      <dl className="flex flex-wrap gap-x-10 gap-y-2 border-t border-rule px-4 py-3 text-sm text-mute sm:px-5">
        {facts.map(([label, value]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
        {summary.held_usd > 0 && (
          <div>
            <dt>On hold</dt>
            <dd>{usd(summary.held_usd)} set aside for the step now running</dd>
          </div>
        )}
      </dl>
    </header>
  );
}
