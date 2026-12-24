import type { Summary } from "../../api/types";
import Track from "../../components/Track";
import { usd, when } from "../../format";
import { runLink } from "../../router";

interface Props {
  run: Summary;
  action: string;
}

/** One open run: what it is, how far it got, and the one thing to do about it. */
export default function RunRow({ run, action }: Props) {
  return (
    <li className={`grid grid-cols-1 items-center gap-x-6 gap-y-3 rounded-2xl bg-sheet p-4 sm:px-5 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)_7rem] ${run.needs_you ? "border-l-8 border-pink" : ""}`}>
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
      {/* The track is drawn for a dark ground. */}
      <div className="rounded-xl bg-band px-3 pt-1 pb-2">
        <Track marks={run.track} />
      </div>
      <a
        href={runLink(run.id)}
        aria-label={`${action}: ${run.title}`}
        className={`rounded-lg px-5 py-2 text-center font-semibold ${run.needs_you ? "bg-pink text-pinkink" : "border-[1.5px] border-rule"}`}
      >
        {action}
      </a>
    </li>
  );
}
