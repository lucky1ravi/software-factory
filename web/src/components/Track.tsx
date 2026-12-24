import type { Mark } from "../api/types";
import Barrier from "./Barrier";
import { doneShare, stateOf, together } from "./phases";

interface Props {
  marks: (Mark & { number?: number | null })[];
}

const WORD = { done: "done", later: "not started", waiting: "waits for you", now: "under way" };

const NAME = {
  done: "text-onmute",
  later: "text-onmute",
  waiting: "font-semibold text-pink",
  now: "font-semibold text-on",
};

/** A run as its phases. Each ends in a gate, where you decide. */
export default function Track({ marks }: Props) {
  const phases = together(marks);
  return (
    <ol className="flex gap-1.5 text-on">
      {phases.map((phase, index) => {
        const state = stateOf(phase);
        return (
          // Each phase is at least as wide as its name, so that no name is cut off.
          <li key={index} className="min-w-0 flex-auto" aria-label={`${phase.name}: ${WORD[state]}`}>
            <span className="flex h-6 items-center gap-1">
              <span className="h-1.5 flex-1 overflow-hidden rounded-full bg-track">
                <span
                  className={`block h-full ${state === "waiting" ? "bg-pink" : "bg-lit"} ${state === "now" ? "animate-pulse" : ""}`}
                  style={{ width: `${Math.max(doneShare(phase), state === "now" ? 0.15 : 0) * 100}%` }}
                />
              </span>
              {phase.gate && <Barrier size={20} open={phase.gate.state === "done"} />}
            </span>
            <span className={`block truncate text-sm leading-tight ${NAME[state]}`}>{phase.name}</span>
          </li>
        );
      })}
    </ol>
  );
}
