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
  return phases;
}

export type PhaseState = "done" | "later" | "waiting" | "now";

export function stateOf(phase: Phase): PhaseState {
  const all = phase.gate ? [...phase.steps, phase.gate] : phase.steps;
  if (all.every((mark) => mark.state === "done")) return "done";
  if (all.some((mark) => mark.state === "waiting")) return "waiting";
  return all.some((mark) => mark.state !== "later") ? "now" : "later";
}

/** How much of a phase's work is done, from 0 to 1. */
export function doneShare(phase: Phase): number {
  if (!phase.steps.length) return stateOf(phase) === "done" ? 1 : 0;
  return phase.steps.filter((step) => step.state === "done").length / phase.steps.length;
}
