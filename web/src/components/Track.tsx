import type { Mark } from "../api/types";
import GateMark from "./GateMark";
import { doneShare, stateOf, together, type Phase } from "./phases";

interface Props {
  marks: (Mark & { number?: number | null })[];
  /** One line of short bars, where only the phase in hand has its name. */
  small?: boolean;
}

/** More phases than this have no room for their names side by side. */
const MOST = 6;

const WORD = { done: "done", later: "not started", waiting: "waits for you", now: "under way" };

const NAME = {
  done: "text-mute",
  later: "text-mute",
  waiting: "font-semibold text-attn",
  now: "font-semibold text-ink",
};

function Bar({ phase }: { phase: Phase }) {
  const state = stateOf(phase);
  const share = state === "waiting" ? 1 : Math.max(doneShare(phase), state === "now" ? 0.15 : 0);
  return (
    <span className="h-1.5 min-w-0 flex-1 overflow-hidden rounded-full bg-rule">
      <span
        className={`block h-full rounded-full transition-[width] duration-500 ease-settle ${state === "waiting" ? "bg-attn" : "bg-primary"} ${state === "now" ? "animate-pulse" : ""}`}
        style={{ width: `${share * 100}%` }}
      />
    </span>
  );
}

/** A run as its phases. Each ends in a gate, where you decide. */
export default function Track({ marks, small = false }: Props) {
  const phases = together(marks);
  const at = phases.findIndex((phase) => stateOf(phase) !== "done");
  const here = phases[at];
  const names = !small && phases.length <= MOST;
  return (
    <div>
      <ol className={`flex text-ink ${names ? "gap-1.5" : "gap-1"}`}>
        {phases.map((phase, index) => {
          const state = stateOf(phase);
          return (
            <li key={index} className="min-w-0 flex-1" aria-label={`${phase.name}: ${WORD[state]}`}>
              <span className={`flex items-center gap-1.5 ${names ? "h-6" : "h-2"}`}>
                <Bar phase={phase} />
                {names && phase.gate && <GateMark state={phase.gate.state} />}
              </span>
              {names && <span className={`block truncate text-sm leading-tight ${NAME[state]}`}>{phase.name}</span>}
            </li>
          );
        })}
      </ol>
      {!names && (
        <p className="mt-1.5 text-sm text-mute">
          {here ? <><span className={NAME[stateOf(here)]}>{here.name}</span>, phase {at + 1} of {phases.length}</> : "All phases are done"}
        </p>
      )}
    </div>
  );
}
