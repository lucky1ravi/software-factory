import type { Step } from "../../api/types";
import Barrier from "../../components/Barrier";
import { phasesOf, stateOf, type Phase } from "../../components/phases";
import Track from "../../components/Track";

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

const HERE = ["waiting", "working", "ready", "stopped"];

function StepLine({ step }: { step: Step }) {
  const gate = step.kind === "gate";
  const words = [step.task, WORD[step.state], step.tries > 1 ? `${step.tries} tries` : ""];
  return (
    <li
      aria-current={HERE.includes(step.state) ? "step" : undefined}
      className="flex items-center gap-2 rounded-lg px-2 py-1 aria-[current=step]:bg-band-soft"
    >
      {gate ? (
        <Barrier size={24} open={step.state === "done"} />
      ) : (
        <span className={`grid size-6 shrink-0 place-items-center rounded-full text-sm font-semibold ${RING[step.state] ?? "border-2 border-track"}`}>
          {step.number}
        </span>
      )}
      <span className="leading-tight">
        <span className="font-semibold">{gate ? `Gate ${step.number}: ${step.label}` : step.label}</span>
        <span className="ml-2 text-sm text-onmute">{words.filter(Boolean).join(", ")}</span>
      </span>
    </li>
  );
}

function PhaseSteps({ phase }: { phase: Phase<Step> }) {
  return (
    <ul className="mt-2 grid gap-x-4 sm:grid-cols-2 lg:grid-cols-3">
      {phase.steps.map((step, index) => <StepLine key={index} step={step} />)}
      {phase.gate && <StepLine step={phase.gate} />}
    </ul>
  );
}

/** Where the run is: its phases, the steps of the one in hand, and the rest on request. */
export default function StepRail({ steps }: Props) {
  const phases = phasesOf(steps);
  const current = phases.find((phase) => ["waiting", "now"].includes(stateOf(phase)));
  return (
    <div className="mt-5">
      <Track marks={steps} />
      {current && <PhaseSteps phase={current} />}
      <details className="mt-2">
        <summary className="font-semibold text-onmute">All {steps.length} steps</summary>
        {phases.map((phase, index) => (
          <div key={index} className="mt-3">
            <h3 className="text-onmute">{phase.name}</h3>
            <PhaseSteps phase={phase} />
          </div>
        ))}
      </details>
    </div>
  );
}
