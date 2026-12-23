import type { Summary } from "../../api/types";
import Barrier from "../../components/Barrier";
import { usd, when } from "../../format";
import { runLink } from "../../router";

interface Props {
  run: Summary;
  action: string;
}

export default function RunRow({ run, action }: Props) {
  return (
    <div className="flex items-center gap-4 border-t border-rule py-3 first:border-t-0">
      {run.needs_you && <Barrier />}
      <div className="min-w-0 flex-1">
        <h3>{run.title}</h3>
        <p className="text-mute">
          {run.headline}
          {run.since ? `, since ${when(run.since)}` : ""}. {usd(run.spent_usd)} of {usd(run.limit_usd)}.
        </p>
      </div>
      <a
        href={runLink(run.id)}
        aria-label={`${action}: ${run.title}`}
        className={`rounded-lg px-5 py-2 font-semibold ${run.needs_you ? "bg-pink text-pinkink" : "border-[1.5px] border-rule"}`}
      >
        {action}
      </a>
    </div>
  );
}
