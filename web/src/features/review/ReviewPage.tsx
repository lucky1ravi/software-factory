import type { CommandName, Detail } from "../../api/types";
import { useTitle } from "../../components/useTitle";
import { afterApproval, afterSendingBack } from "../flow/coming";
import Sent from "../flow/Sent";
import { useForget } from "../flow/useChoices";
import { useEnd, type End } from "../flow/useEnd";
import Steps from "./Steps";

/** Where this device keeps the choices that aren't sent yet. */
export const reviewOf = (id: string) => `review:${id}`;

const SOON = "The factory picks it up in about a minute.";

export const approved = (detail: Detail): End => ({ kind: "approve", title: "Your approval is sent", about: SOON, coming: afterApproval(detail) });

export const sentBack = (detail: Detail, title = "The work is sent back", agent = ""): End => ({
  kind: "send-back",
  title,
  about: `${SOON} This gate comes back to you when the changes are made.`,
  coming: afterSendingBack(detail, agent),
});

interface Props {
  detail: Detail;
  /** An agent works on this run now. */
  busy: boolean;
  /** There is no newer run for the same request. */
  current: boolean;
  /** Which step the address names. Without one, it goes on where the person stopped. */
  step: number | null;
}

/** Everything to look at before a gate, one thing at a time. */
export default function ReviewPage({ detail, busy, current, step }: Props) {
  const { summary } = detail;
  const usual = (command: CommandName) => (command === "approve" ? approved(detail) : sentBack(detail));
  const { over, waits, finish } = useEnd(detail, "gate", usual);
  useForget(reviewOf(summary.id), !waits);
  useTitle(`Review: ${summary.title}`);
  if (over) return <Sent id={summary.id} {...over} />;
  if (!waits || !current) return <Sent id={summary.id} title="Nothing to review now" about="This request doesn't wait at a gate." />;
  // News about the tests changes nothing about the choices. Only new work starts them again.
  return <Steps key={summary.since} detail={detail} busy={busy} step={step} onSent={finish} />;
}
