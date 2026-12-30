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
    <li className="grid items-center gap-x-6 gap-y-3 px-4 py-4 transition-colors hover:bg-soft/60 sm:px-5 @3xl/main:grid-cols-[minmax(0,1fr)_minmax(0,15rem)_7.5rem]">
      <div className="min-w-0">
        <h3 className="text-base leading-snug">
          <a href={runLink(run.id)} className="hover:text-primary hover:underline hover:underline-offset-4">{run.title}</a>
        </h3>
        <p className="text-mute">
          <span className={run.needs_you ? "font-medium text-ink" : ""}>{run.headline}</span>
          {run.since && `, ${when(run.since)}`}
        </p>
        <p className="text-sm text-mute">
          {run.app ? `${run.app}, ` : ""}
          {usd(run.spent_usd)} of {usd(run.limit_usd)}
        </p>
      </div>
      <Track marks={run.track} small />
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
