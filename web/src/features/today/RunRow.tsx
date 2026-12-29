import type { Summary } from "../../api/types";
import { BUTTON, LOOKS } from "../../components/Button";
import Track from "../../components/Track";
import { usd, when } from "../../format";
import { nextLink, runLink } from "../../router";

interface Props {
  run: Summary;
  action: string;
}

/** One open run: what it is, how far it got, and the one thing to do about it. */
export default function RunRow({ run, action }: Props) {
  return (
    <li className={`grid grid-cols-1 items-center gap-x-6 gap-y-3 rounded-xl border border-rule bg-sheet p-4 sm:px-5 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)_7rem] ${run.needs_you ? "border-l-4 border-l-attn" : ""}`}>
      <div className="min-w-0">
        <h3 className="text-lg leading-snug">{run.title}</h3>
        <p className={run.needs_you ? "font-semibold" : "text-mute"}>
          {run.headline}
          {run.since ? `, since ${when(run.since)}` : ""}
        </p>
        <p className="text-sm text-mute">
          {run.app ? `${run.app}, ` : ""}
          {usd(run.spent_usd)} of {usd(run.limit_usd)}
        </p>
      </div>
      <div className="min-w-0">
        <Track marks={run.track} />
      </div>
      <a
        href={run.needs_you ? nextLink(run) : runLink(run.id)}
        aria-label={`${action}: ${run.title}`}
        className={`${BUTTON} ${run.needs_you ? LOOKS.main : LOOKS.plain}`}
      >
        {action}
      </a>
    </li>
  );
}
