import type { Detail, Summary } from "../../api/types";
import Band from "../../components/Band";
import Track from "../../components/Track";
import { usd } from "../../format";

function state(summary: Summary): [string, string] {
  if (summary.needs_you) return ["Needs you", "bg-attn text-attnink"];
  if (summary.status === "done") return ["Finished", "border border-ok text-ok"];
  if (summary.status === "stopped") return ["Stopped", "bg-warnsoft text-warn"];
  return ["Under way", "bg-soft"];
}

/** Which request this is, what it costs and how far it got. */
export default function RunHeader({ detail }: { detail: Detail }) {
  const { summary } = detail;
  const [word, look] = state(summary);
  return (
    <Band
      title={summary.title}
      above={
        <p className="mb-1 text-sm text-mute">
          <a href="#/" className="underline underline-offset-4">Today</a>
          <span aria-hidden="true"> / </span>
          Request {summary.issue}
        </p>
      }
    >
      <p className="mt-1.5 flex flex-wrap items-center gap-x-5 gap-y-1 text-mute">
        <span className={`rounded px-2 py-0.5 text-sm font-semibold ${look}`}>{word}</span>
        <span>{summary.headline}</span>
        {summary.app && <span>App <b className="text-ink">{summary.app}</b></span>}
        <span>
          <b className="text-ink">{usd(summary.spent_usd - summary.held_usd)}</b> used of {usd(summary.limit_usd)}
          {summary.held_usd > 0 && `, and ${usd(summary.held_usd)} set aside for the step now running`}
        </span>
        <span><b className="text-ink">{Math.round(detail.minutes_used)} min</b> of agent time</span>
      </p>
      <div className="mt-3"><Track marks={detail.steps} /></div>
    </Band>
  );
}
