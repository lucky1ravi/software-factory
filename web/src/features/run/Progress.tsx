import type { Detail, Step } from "../../api/types";
import Card from "../../components/Card";
import { phasesOf, stateOf, type Phase, type PhaseState } from "../../components/phases";
import { when } from "../../format";

const HERE = ["waiting", "working", "ready", "stopped"];

const WORD: Record<string, string> = {
  done: "done",
  later: "not started",
  waiting: "waits for you",
  working: "working",
  ready: "next",
  stopped: "stopped",
  skipped: "not needed",
};

const DOT: Record<string, string> = {
  done: "border-primary bg-primary text-primaryink",
  waiting: "border-attn bg-attn text-attnink",
  working: "border-primary",
  ready: "border-primary",
  stopped: "border-warn bg-warnsoft text-warn",
  later: "border-rule",
  skipped: "border-transparent text-mute",
};

const SIGN: Record<string, string> = { done: "✓", waiting: "!", stopped: "×", skipped: "–" };

// A column of the task table says what happens, not who does it.
const COLUMN: Record<string, string> = { Builder: "Build", Verifier: "Check", "Security Reviewer": "Security" };

const PHASE: Record<PhaseState, string> = { done: "Done", later: "Not started", waiting: "Waits for you", now: "Under way" };

/** An agent that the route passed by without any work wasn't needed for this change. */
function stateFor(step: Step): string {
  return step.kind === "agent" && step.state === "done" && step.tries === 0 ? "skipped" : step.state;
}

const column = (step: Step) => (step.kind === "gate" ? "Merge" : (COLUMN[step.label] ?? step.label));

const full = (step: Step) => (step.kind === "gate" ? `Gate ${step.number}: ${step.label}` : step.label);

function Dot({ step }: { step: Step }) {
  const state = stateFor(step);
  return (
    <span className={`relative grid size-6 shrink-0 place-items-center border-2 text-xs font-bold leading-none ${step.kind === "gate" ? "rounded" : "rounded-full"} ${DOT[state] ?? DOT.later}`}>
      <span aria-hidden="true">{SIGN[state]}</span>
      {state === "working" && <span aria-hidden="true" className="absolute size-2.5 animate-pulse rounded-full bg-primary" />}
      <span className="sr-only">{WORD[state] ?? state}</span>
    </span>
  );
}

/** The work in hand in words: who, on which task, since when, and what comes after. */
function Now({ detail, tasks }: { detail: Detail; tasks: string[] }) {
  const at = detail.steps.findIndex((step) => HERE.includes(step.state));
  const here = detail.steps[at];
  if (!here) return null;
  const title = detail.tasks.find((task) => task.id === here.task)?.title;
  const gate = detail.steps.findIndex((step, index) => index > at && step.kind === "gate");
  const after = gate < 0 ? [] : detail.steps.slice(at + 1, gate + 1);
  const next = after.map((step) => (step.kind === "gate" ? `you decide at Gate ${step.number}` : step.label));
  const line =
    here.state === "working" ? `${here.label} is working`
    : here.state === "ready" ? `Next: ${full(here)}`
    : here.state === "stopped" ? `Stopped at ${full(here)}`
    : here.kind === "gate" ? `Waits for you at ${full(here)}`
    : `${here.label} waits`;
  const facts = [
    here.since ? `Started ${when(here.since)}.` : "",
    here.tries > 1 ? `Try ${here.tries}.` : "",
    next.length ? `After this: ${next.join(", then ")}.` : "",
  ].filter(Boolean);
  return (
    <div className={`mb-4 rounded-lg p-3 ${here.state === "waiting" ? "border border-attn" : "bg-soft"}`}>
      <p className="font-head text-xl font-semibold leading-tight">{line}</p>
      {here.task && (
        <p>
          Task {tasks.indexOf(here.task) + 1} of {tasks.length}
          {title && <>: <b>{title}</b></>}
        </p>
      )}
      {facts.length > 0 && <p className="text-sm text-mute">{facts.join(" ")}</p>}
    </div>
  );
}

function Steps({ steps }: { steps: Step[] }) {
  return (
    <ul className="flex flex-wrap gap-x-6 gap-y-2">
      {steps.map((step, index) => (
        <li key={index} aria-current={HERE.includes(step.state) ? "step" : undefined} className="flex items-center gap-2">
          <Dot step={step} />
          <span>
            <span className={step.state === "later" ? "text-mute" : "font-semibold"}>{full(step)}</span>
            {step.tries > 1 && <span className="ml-1.5 text-sm text-mute">{step.tries} tries</span>}
          </span>
        </li>
      ))}
    </ul>
  );
}

/** One line for each task, so that seven tasks don't become thirty steps. */
function Tasks({ detail, steps, tasks }: { detail: Detail; steps: Step[]; tasks: string[] }) {
  const columns = [...new Set(steps.map(column))];
  return (
    <table className="w-full text-left">
      <thead>
        <tr className="text-sm text-mute">
          <th scope="col" className="py-1 font-normal">Task</th>
          {columns.map((name) => <th key={name} scope="col" className="w-14 py-1 text-center font-normal sm:w-20">{name}</th>)}
        </tr>
      </thead>
      <tbody>
        {tasks.map((task, index) => {
          const own = steps.filter((step) => step.task === task);
          const current = own.some((step) => HERE.includes(step.state));
          const later = own.every((step) => step.state === "later");
          return (
            <tr key={task} aria-current={current ? "step" : undefined} className={`border-t border-rule ${current ? "bg-soft" : ""}`}>
              <th scope="row" className={`px-2 py-2 font-normal ${current ? "font-semibold" : ""} ${later ? "text-mute" : ""}`}>
                <span className="mr-2 text-mute">{index + 1}</span>
                {detail.tasks.find((one) => one.id === task)?.title ?? task}
              </th>
              {columns.map((name) => {
                const step = own.find((one) => column(one) === name);
                return (
                  <td key={name} className="py-2 text-center align-middle">
                    {step && <span className="inline-grid place-items-center"><Dot step={step} /></span>}
                    {step && step.tries > 1 && <span className="block text-xs text-mute">{step.tries} tries</span>}
                  </td>
                );
              })}
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

/** All the tasks of a big change are one "Build". */
function grouped(steps: Step[]): Phase<Step>[] {
  const phases = phasesOf(steps);
  const builds = phases.filter((phase) => phase.name === "Build" || phase.name.startsWith("Build "));
  if (builds.length < 2) return phases;
  const all = builds.flatMap((phase) => (phase.gate ? [...phase.steps, phase.gate] : phase.steps));
  const at = phases.indexOf(builds[0]!);
  return [...phases.slice(0, at), { name: "Build", steps: all, gate: null }, ...phases.slice(at + builds.length)];
}

/** Where the run is: what happens now, and each phase, with the one in hand open. */
export default function Progress({ detail }: { detail: Detail }) {
  const tasks = [...new Set(detail.steps.flatMap((step) => (step.task ? [step.task] : [])))];
  const phases = grouped(detail.steps);
  const current = phases.find((phase) => stateOf(phase) !== "done");
  return (
    <Card title="Progress">
      <Now detail={detail} tasks={tasks} />
      <ul className="divide-y divide-rule">
        {phases.map((phase) => {
          const all = phase.gate ? [...phase.steps, phase.gate] : phase.steps;
          const state = stateOf(phase);
          const inTasks = all.filter((step) => step.task);
          const rest = all.filter((step) => !step.task);
          const through = tasks.filter((task) => inTasks.filter((step) => step.task === task).every((step) => step.state === "done"));
          return (
            <li key={phase.name}>
              <details className="group" open={phase === current}>
                <summary className="flex flex-wrap items-baseline gap-x-3 py-2">
                  <span aria-hidden="true" className="w-3 text-mute transition-transform group-open:rotate-90">›</span>
                  <h3 className={state === "later" ? "text-mute" : ""}>{phase.name}</h3>
                  <span className={`text-sm ${state === "waiting" ? "font-semibold text-attn" : "text-mute"}`}>
                    {inTasks.length ? `${through.length} of ${tasks.length} tasks done` : PHASE[state]}
                  </span>
                </summary>
                <div className="space-y-3 pb-3">
                  {rest.length > 0 && <Steps steps={rest} />}
                  {inTasks.length > 0 && <Tasks detail={detail} steps={inTasks} tasks={tasks} />}
                </div>
              </details>
            </li>
          );
        })}
      </ul>
    </Card>
  );
}
