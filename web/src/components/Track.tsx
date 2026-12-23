import type { Mark } from "../api/types";
import Barrier from "./Barrier";

interface Props {
  marks: Mark[];
}

const DOT: Record<string, string> = {
  done: "size-2.5 bg-lit",
  later: "size-2.5 bg-track",
  waiting: "size-4 bg-pink ring-4 ring-pink/30",
  stopped: "size-4 bg-white ring-4 ring-white/20",
  working: "size-4 bg-white ring-4 ring-white/20 animate-pulse",
  ready: "size-4 bg-white ring-4 ring-white/20",
};

/** A run as one line: dots are agents, barriers are the gates that need you. */
export default function Track({ marks }: Props) {
  const done = marks.filter((mark) => mark.state === "done").length;
  return (
    <ol className="flex items-center text-on" aria-label={`${done} of ${marks.length} steps done`}>
      {marks.map((mark, index) => (
        <li key={index} className="relative flex h-10 flex-1 items-center justify-center" title={`${mark.label}: ${mark.state}`}>
          <span className={`absolute left-0 right-0 h-1 ${mark.state === "done" ? "bg-lit" : "bg-track"}`} />
          {mark.kind === "gate" ? (
            <span className="relative rounded-lg bg-band px-0.5">
              <Barrier size={24} open={mark.state === "done"} />
            </span>
          ) : (
            <span className={`relative rounded-full ${DOT[mark.state] ?? DOT.later}`} />
          )}
        </li>
      ))}
    </ol>
  );
}
