import type { Mark } from "../api/types";

/** The work between two gates. A gate is where a phase ends and a person decides. */
export interface Phase<T extends Mark = Mark> {
  name: string;
  steps: T[];
  gate: T | null;
}

const NAMES: Record<string, string> = { "1": "Scope", "2": "Design", "3": "Build", "4": "Release" };

export function phasesOf<T extends Mark & { number?: number | null }>(marks: T[]): Phase<T>[] {
  const phases: Phase<T>[] = [];
  let steps: T[] = [];
  for (const mark of marks) {
    // With several apps, what follows one app's last gate doesn't belong to the next one.
    if (steps.length && steps[0]!.app && steps[0]!.app !== mark.app) {
      phases.push({ name: "Docs", steps, gate: null });
      steps = [];
    }
    // Until the tasks are planned, the building is one step with its gates inside.
    if (mark.kind === "each_task") {
      phases.push({ name: "Build", steps: [...steps, mark], gate: null });
      steps = [];
      continue;
    }
    if (mark.kind !== "gate") {
      steps.push(mark);
      continue;
    }
    const number = String(mark.number ?? mark.label.replace(/\D/g, ""));
    phases.push({ name: NAMES[number] ?? mark.label, steps, gate: mark });
    steps = [];
  }
  if (steps.length) {
    phases.push({ name: phases.length ? "Docs" : "Work", steps, gate: null });
  }
  return numbered(phases.map(forApp));
}

/** A phase of one app, in a run that changes several, says which app. */
function forApp<T extends Mark>(phase: Phase<T>): Phase<T> {
  const app = phase.gate?.app ?? phase.steps[0]?.app;
  return app ? { ...phase, name: `${phase.name}: ${app}` } : phase;
}

/** A big change is built in several tasks. Their phases are told apart by number. */
function numbered<T extends Mark>(phases: Phase<T>[]): Phase<T>[] {
  return phases.map((phase, index) => {
    const same = phases.filter((other) => other.name === phase.name);
    if (same.length === 1) return phase;
    const before = phases.slice(0, index).filter((other) => other.name === phase.name);
    return { ...phase, name: `${phase.name} ${before.length + 1}` };
  });
}

export type PhaseState = "done" | "later" | "waiting" | "now";

export function stateOf(phase: Phase): PhaseState {
  const all = phase.gate ? [...phase.steps, phase.gate] : phase.steps;
  if (all.every((mark) => mark.state === "done")) return "done";
  if (all.some((mark) => mark.state === "waiting")) return "waiting";
  return all.some((mark) => mark.state !== "later") ? "now" : "later";
}

/** One "Build" for all the tasks of a big change, saying which one is in hand. */
export function together<T extends Mark & { number?: number | null }>(marks: T[]): Phase<T>[] {
  const phases = phasesOf(marks);
  const builds = phases.filter((phase) => phase.name.startsWith("Build "));
  const first = builds[0];
  if (!first) return phases;
  const open = builds.findIndex((phase) => stateOf(phase) !== "done");
  const started = open > 0 || (open === 0 && stateOf(first) !== "later");
  const gates = builds.flatMap((phase) => (phase.gate ? [phase.gate] : []));
  const all: Phase<T> = {
    name: started ? `Build ${open + 1}/${builds.length}` : "Build",
    steps: builds.flatMap((phase) => phase.steps),
    // The barrier opens once the last task is through, and shows where you are needed.
    gate: gates.find((gate) => gate.state !== "done") ?? gates.at(-1) ?? null,
  };
  const at = phases.indexOf(first);
  return [...phases.slice(0, at), all, ...phases.slice(at + builds.length)];
}

/** How much of a phase's work is done, from 0 to 1. */
export function doneShare(phase: Phase): number {
  if (!phase.steps.length) return stateOf(phase) === "done" ? 1 : 0;
  return phase.steps.filter((step) => step.state === "done").length / phase.steps.length;
}
