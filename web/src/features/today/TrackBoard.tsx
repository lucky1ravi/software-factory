import type { Summary } from "../../api/types";
import Track from "../../components/Track";
import { runLink } from "../../router";

interface Props {
  runs: Summary[];
}

/** Every open run on one board. */
export default function TrackBoard({ runs }: Props) {
  if (runs.length === 0) return null;
  return (
    <ul className="mt-5">
      {runs.map((run) => (
        <li key={run.id} className="border-t border-band-soft">
          <a href={runLink(run.id)} className="grid items-center gap-x-4 py-2 hover:bg-band-soft/40 md:grid-cols-[16rem_1fr]">
            <span className="leading-tight">
              <span className="block font-semibold">{run.title}</span>
              <span className={`text-sm ${run.needs_you ? "text-pink" : "text-onmute"}`}>{run.headline}</span>
            </span>
            <Track marks={run.track} />
          </a>
        </li>
      ))}
    </ul>
  );
}
