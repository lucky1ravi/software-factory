import type { Step } from "../../api/types";
import GateMark from "../../components/GateMark";
import { phasesOf, type Phase } from "../../components/phases";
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
  done: "bg-primary text-primaryink",
  waiting: "bg-attn text-attnink",
  working: "bg-soft animate-pulse",
  ready: "bg-soft",
  stopped: "bg-warnsoft text-warn",
};

const HERE = ["waiting", "working", "ready", "stopped"];

function name(step: Step): string {
  return step.kind === "gate" ? `Gate ${step.number}: ${step.label}` : step.label;
}

function StepLine({ step }: { step: Step }) {
  const gate = step.kind === "gate";
  const words = [step.task, WORD[step.state], step.tries > 1 ? `${step.tries} tries` : ""];
  return (
    <li
      aria-current={HERE.includes(step.state) ? "step" : undefined}
      className="flex items-center gap-2 rounded-md px-2 py-1 aria-[current=step]:bg-soft"
    >
      {gate ? (
        <span className="grid size-6 shrink-0 place-items-center"><GateMark state={step.state} /></span>
      ) : (
        <span className={`grid size-6 shrink-0 place-items-center rounded-full text-sm font-semibold ${RING[step.state] ?? "border border-rule"}`}>
          {step.number}
        </span>
      )}
      <span className="leading-tight">
        <span className="font-semibold">{name(step)}</span>
        <span className="ml-2 text-sm text-mute">{words.filter(Boolean).join(", ")}</span>
      </span>
    </li>
  );
}

function PhaseSteps({ phase }: { phase: Phase<Step> }) {
  return (
    <ul className="mt-1 grid gap-x-4 sm:grid-cols-2 lg:grid-cols-4">
      {phase.steps.map((step, index) => <StepLine key={index} step={step} />)}
      {phase.gate && <StepLine step={phase.gate} />}
    </ul>
  );
}

/** Where the run is: its phases, the step in hand, and every step on request. */
export default function StepRail({ steps }: Props) {
  const phases = phasesOf(steps);
  const here = steps.find((step) => HERE.includes(step.state));
  return (
    <div className="mt-3">
      <Track marks={steps} />
      <details className="mt-2">
        <summary className="text-mute">
          {here && <>Now: <b className="text-ink">{name(here)}</b>. </>}
          <span className="underline underline-offset-4">All {steps.length} steps</span>
        </summary>
        {phases.map((phase, index) => (
          <div key={index} className="mt-3">
            <h3 className="text-mute">{phase.name}</h3>
            <PhaseSteps phase={phase} />
          </div>
        ))}
      </details>
    </div>
  );
}
