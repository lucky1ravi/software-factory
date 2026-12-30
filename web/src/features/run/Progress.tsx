import type { Detail, Step } from "../../api/types";
import Card from "../../components/Card";
import Icon, { type IconName } from "../../components/Icon";
import { phasesOf, stateOf, type Phase, type PhaseState } from "../../components/phases";
import Tag, { type Tone } from "../../components/Tag";
import { when } from "../../format";

const HERE = ["waiting", "sent", "working", "ready", "stopped"];

const WORD: Record<string, string> = {
  done: "done",
  later: "not started",
  waiting: "waits for you",
  sent: "your decision is sent",
  working: "working",
  ready: "next",
  stopped: "stopped",
  skipped: "not needed",
};

const DOT: Record<string, string> = {
  done: "border-primary bg-primary text-primaryink",
  waiting: "border-attn bg-attn text-attnink",
  sent: "border-primary text-primary",
  working: "border-primary",
  ready: "border-primary",
  stopped: "border-warn bg-warnsoft text-warn",
  later: "border-edge/50",
  skipped: "border-transparent text-mute",
};

const SIGN: Record<string, IconName> = { done: "check", sent: "send", stopped: "close" };

// A column of the task table says what happens, not who does it.
const COLUMN: Record<string, string> = { Builder: "Build", Verifier: "Check", "Security Reviewer": "Security" };

const PHASE: Record<PhaseState, { word: string; tone: Tone }> = {
  done: { word: "Done", tone: "ok" },
  later: { word: "Not started", tone: "quiet" },
  waiting: { word: "Waits for you", tone: "attnsoft" },
  now: { word: "Under way", tone: "info" },
};

/** An agent that the route passed by without any work wasn't needed for this change. */
function stateFor(step: Step): string {
  return step.kind === "agent" && step.state === "done" && step.tries === 0 ? "skipped" : step.state;
}

const column = (step: Step) => (step.kind === "gate" ? "Merge" : (COLUMN[step.label] ?? step.label));

const full = (step: Step) => (step.kind === "gate" ? `Gate ${step.number}: ${step.label}` : step.label);

function Dot({ step }: { step: Step }) {
  const state = stateFor(step);
  return (
    <span className={`relative grid size-5 shrink-0 place-items-center border-[1.5px] text-xs leading-none font-bold ${step.kind === "gate" ? "rounded-[5px]" : "rounded-full"} ${DOT[state] ?? DOT.later}`}>
      {SIGN[state] && <Icon name={SIGN[state]} size={12} />}
      {state === "waiting" && <span aria-hidden="true">!</span>}
      {state === "skipped" && <span aria-hidden="true">–</span>}
      {state === "working" && <span aria-hidden="true" className="absolute size-2 animate-pulse rounded-full bg-primary" />}
      <span className="sr-only">{WORD[state] ?? state}</span>
    </span>
  );
}

/** Two apps both have a T-001, so a task is told apart by its app too. */
const keyOf = (step: { app?: string | null; task: string | null }) => `${step.app ?? ""}/${step.task}`;

const titleOf = (detail: Detail, step: Step) =>
  detail.tasks.find((one) => one.id === step.task && (one.app ?? "") === (step.app ?? ""))?.title;

const tasksOf = (steps: Step[]) => [...new Set(steps.flatMap((step) => (step.task ? [keyOf(step)] : [])))];

/** The work in hand in words: who, on which task, since when, and what comes after. */
function Now({ detail }: { detail: Detail }) {
  const at = detail.steps.findIndex((step) => HERE.includes(step.state));
  const here = detail.steps[at];
  if (!here) return null;
  const title = titleOf(detail, here);
  const tasks = tasksOf(detail.steps.filter((step) => step.app === here.app));
  const gate = detail.steps.findIndex((step, index) => index > at && step.kind === "gate");
  const after = gate < 0 ? [] : detail.steps.slice(at + 1, gate + 1);
  // What follows a decision depends on it, and the factory hasn't read it yet.
  const next = here.state === "sent" ? [] : after.map((step) => (step.kind === "gate" ? `you decide at Gate ${step.number}` : step.label));
  const line =
    here.state === "working" ? `${here.label} is working`
    : here.state === "ready" ? `Next: ${full(here)}`
    : here.state === "stopped" ? `Stopped at ${full(here)}`
    : here.state === "sent" ? (here.kind === "gate" ? `Your decision at Gate ${here.number} is sent` : `Your answer to the ${here.label} is sent`)
    : here.kind === "gate" ? `Waits at ${full(here)}`
    : `${here.label} waits`;
  const facts = [
    here.since ? `Started ${when(here.since)}.` : "",
    here.tries > 1 ? `Try ${here.tries}.` : "",
    next.length ? `After this: ${next.join(", then ")}.` : "",
  ].filter(Boolean);
  return (
    <div className="flex gap-3">
      <span className="mt-0.5"><Dot step={here} /></span>
      <div>
        <p className="text-base leading-snug font-semibold">{line}</p>
        {here.app && <p>App: <b className="font-semibold">{here.app}</b></p>}
        {here.task && (
          <p>
            Task {tasks.indexOf(keyOf(here)) + 1} of {tasks.length}
            {title && <>: <b className="font-semibold">{title}</b></>}
          </p>
        )}
        {facts.length > 0 && <p className="text-mute">{facts.join(" ")}</p>}
      </div>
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
            <span className={step.state === "later" ? "text-mute" : "font-medium"}>{full(step)}</span>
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
          const own = steps.filter((step) => keyOf(step) === task);
          const current = own.some((step) => HERE.includes(step.state));
          const later = own.every((step) => step.state === "later");
          return (
            <tr key={task} aria-current={current ? "step" : undefined} className={`border-t border-rule ${current ? "bg-soft" : ""}`}>
              <th scope="row" className={`px-2 py-2 ${current ? "font-semibold" : "font-normal"} ${later ? "text-mute" : ""}`}>
                <span className="mr-2 text-mute">{index + 1}</span>
                {(own[0] && titleOf(detail, own[0])) ?? own[0]?.task}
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

/** All the tasks of a big change are one "Build", for each app. */
function grouped(steps: Step[]): Phase<Step>[] {
  const phases = phasesOf(steps);
  const appOf = (phase: Phase<Step>) => phase.gate?.app ?? phase.steps[0]?.app ?? "";
  const isBuild = (phase: Phase<Step>) => /^Build\b/.test(phase.name);
  const found: Phase<Step>[] = [];
  for (const phase of phases) {
    const before = found.at(-1);
    if (before && isBuild(before) && isBuild(phase) && appOf(before) === appOf(phase)) {
      const inBefore = before.gate ? [...before.steps, before.gate] : before.steps;
      const inThis = phase.gate ? [...phase.steps, phase.gate] : phase.steps;
      const app = appOf(phase);
      found[found.length - 1] = { name: app ? `Build: ${app}` : "Build", steps: [...inBefore, ...inThis], gate: null };
    } else found.push(phase);
  }
  return found;
}

/** Where the run is: what happens now, and each phase, with the one in hand open. */
export default function Progress({ detail }: { detail: Detail }) {
  const phases = grouped(detail.steps);
  const current = phases.find((phase) => stateOf(phase) !== "done");
  return (
    <Card title="Progress">
      <Now detail={detail} />
      <ul className="mt-3 divide-y divide-rule border-t border-rule">
        {phases.map((phase) => {
          const all = phase.gate ? [...phase.steps, phase.gate] : phase.steps;
          const { word, tone } = PHASE[stateOf(phase)];
          const inTasks = all.filter((step) => step.task);
          const rest = all.filter((step) => !step.task);
          const tasks = tasksOf(inTasks);
          const through = tasks.filter((task) => inTasks.filter((step) => keyOf(step) === task).every((step) => step.state === "done"));
          return (
            <li key={phase.name}>
              {/* What needs you has its own card, so then the steps stay closed. */}
              <details open={phase === current && !detail.summary.needs_you}>
                <summary className="flex min-h-11 items-center hover:text-primary">
                  <h3 className="flex-1">{phase.name}</h3>
                  <Tag tone={tone}>{inTasks.length ? `${through.length} of ${tasks.length} tasks done` : word}</Tag>
                </summary>
                <div className="space-y-3 pt-1 pb-4">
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
