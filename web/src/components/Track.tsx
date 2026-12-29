import type { Mark } from "../api/types";
import GateMark from "./GateMark";
import { doneShare, stateOf, together } from "./phases";

interface Props {
  marks: (Mark & { number?: number | null })[];
}

const WORD = { done: "done", later: "not started", waiting: "waits for you", now: "under way" };

const NAME = {
  done: "text-mute",
  later: "text-mute",
  waiting: "font-semibold text-attn",
  now: "font-semibold text-ink",
};

/** A run as its phases. Each ends in a gate, where you decide. */
export default function Track({ marks }: Props) {
  const phases = together(marks);
  return (
    <ol className="flex flex-wrap gap-x-1.5 gap-y-1 text-ink">
      {phases.map((phase, index) => {
        const state = stateOf(phase);
        return (
          // Each phase is at least as wide as its name. Where they don't fit, they go to a second line.
          <li key={index} className="flex-auto" aria-label={`${phase.name}: ${WORD[state]}`}>
            <span className="flex h-6 items-center gap-1">
              <span className="h-1.5 flex-1 overflow-hidden rounded-full bg-rule">
                <span
                  className={`block h-full ${state === "waiting" ? "bg-attn" : "bg-primary"} ${state === "now" ? "animate-pulse" : ""}`}
                  style={{ width: `${Math.max(doneShare(phase), state === "now" ? 0.15 : 0) * 100}%` }}
                />
              </span>
              {phase.gate && <GateMark state={phase.gate.state} />}
            </span>
            <span className={`block whitespace-nowrap text-sm leading-tight ${NAME[state]}`}>{phase.name}</span>
          </li>
        );
      })}
    </ol>
  );
}
