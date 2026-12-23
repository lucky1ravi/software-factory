import { useEffect, useRef } from "react";

import type { Step } from "../../api/types";
import Barrier from "../../components/Barrier";

interface Props {
  steps: Step[];
}

const WORD: Record<string, string> = {
  done: "Done",
  later: "",
  waiting: "Waiting",
  working: "Working",
  ready: "Next",
  stopped: "Stopped",
};

const RING: Record<string, string> = {
  done: "bg-lit text-band",
  waiting: "bg-pink text-pinkink",
  working: "bg-white text-band animate-pulse",
  ready: "bg-white text-band",
  stopped: "bg-warnsoft text-warn",
};

export default function StepRail({ steps }: Props) {
  const rail = useRef<HTMLOListElement>(null);
  const at = steps.findIndex((step) => step.state !== "done" && step.state !== "later");
  // A long route doesn't fit, so the step in hand is brought to the middle.
  useEffect(() => {
    const list = rail.current;
    const item = list?.children[at] as HTMLElement | undefined;
    if (list && item) list.scrollLeft = item.offsetLeft - (list.clientWidth - item.clientWidth) / 2;
  }, [at]);
  return (
    <ol ref={rail} className="relative mt-5 flex gap-1 overflow-x-auto pb-1">
      {steps.map((step, index) => (
        <li
          key={index}
          aria-current={["waiting", "working", "ready", "stopped"].includes(step.state) ? "step" : undefined}
          className="flex min-w-24 flex-1 flex-col items-center rounded-xl px-1 py-2 text-center aria-[current=step]:bg-band-soft"
        >
          {step.kind === "gate" ? (
            <Barrier size={36} open={step.state === "done"} />
          ) : (
            <span className={`grid size-9 place-items-center rounded-full font-head font-semibold ${RING[step.state] ?? "border-2 border-track"}`}>
              {step.number}
            </span>
          )}
          <span className="mt-1 text-sm font-semibold leading-tight">
            {step.kind === "gate" ? `Gate ${step.number}` : step.label}
          </span>
          {step.task && <span className="text-xs text-onmute">{step.task}</span>}
          <span className="text-xs text-onmute">
            {WORD[step.state]}
            {step.tries > 1 ? `, ${step.tries} tries` : ""}
          </span>
        </li>
      ))}
    </ol>
  );
}
