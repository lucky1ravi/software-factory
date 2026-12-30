import type { Detail, Step } from "../../api/types";
import type { Coming } from "./Sent";

/** From a step on, everything up to the next time that a person is asked. */
export function until(steps: Step[], from: number): Coming[] {
  if (from < 0) return [];
  const gate = steps.findIndex((step, at) => at >= from && step.kind === "gate");
  // The same agent works several times in a row where there are several tasks. Once is enough.
  const names = steps.slice(from, gate < 0 ? undefined : gate).map((step) => step.label);
  const agents = names.filter((name, at) => name !== names[at - 1]).map((who) => ({ who }));
  return gate < 0 ? agents : [...agents, { who: `You decide at Gate ${steps[gate]!.number}: ${steps[gate]!.label}`, you: true }];
}

const here = ({ steps }: Detail) => steps.findIndex((step) => step.state === "waiting");

/** What follows when the work goes on where it waits now. */
export const afterAnswer = (detail: Detail) => until(detail.steps, here(detail));

/** What follows an approval. */
export const afterApproval = (detail: Detail) => (here(detail) < 0 ? [] : until(detail.steps, here(detail) + 1));

/** What follows when the work goes back to an agent. */
export function afterSendingBack(detail: Detail, agent: string): Coming[] {
  const label = detail.actions.send_back_to.find((one) => one.agent === agent)?.label ?? "";
  const before = detail.steps.slice(0, Math.max(here(detail), 0));
  return until(detail.steps, before.map((step) => step.kind === "agent" && label.endsWith(step.label)).lastIndexOf(true));
}
