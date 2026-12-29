import { useEffect, useRef, type KeyboardEvent } from "react";
import { flushSync } from "react-dom";

import { useDecide } from "../../api/queries";
import type { Decision, Detail } from "../../api/types";
import Button from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import { reviewLink, runLink } from "../../router";
import { newPrototype, openAddress } from "../run/prototype";
import DecideStep from "./DecideStep";
import DetailsStep from "./DetailsStep";
import FaultsStep from "./FaultsStep";
import FinishStep from "./FinishStep";
import LookStep from "./LookStep";
import NumbersStep from "./NumbersStep";
import Parts from "./Parts";
import { changes, isDecided, many, message, OWN, record, stepsOf, whoCorrects, type Part } from "./picked";
import { usePhone } from "./usePhone";
import { forget, usePicked } from "./usePicked";

/** What was sent, and what happens then. */
export interface Sent {
  title: string;
  about: string;
}

interface Props {
  id: string;
  detail: Detail;
  /** An agent works on this run now. */
  busy: boolean;
  /** Which step the address names. Without one, it goes on where the person stopped. */
  step: number | null;
  onSent: (sent: Sent) => void;
}

const WIDE = "mx-auto max-w-6xl";
const SIDES = "px-4 sm:px-6 lg:px-8";
const SOON = "The factory picks it up in about a minute.";

/** The review itself: where you are, one thing to look at, and the way on. */
export default function Steps({ id, detail, busy, step, onSent }: Props) {
  const { review, summary, seen, actions } = detail;
  const { picked, change, again } = usePicked(id, summary.since ?? "", review);
  const decide = useDecide(id);
  const main = useRef<HTMLDivElement>(null);
  const steps = stepsOf(review);
  const now = Math.min(step ?? picked.step, steps.length - 1);
  const { part, at } = steps[now]!;
  const waits = decide.isPending || busy;
  const count = changes(review, picked).length;
  const decided = review.decisions.filter((_, place) => isDecided(picked, place)).length;
  const here = detail.steps.find((one) => one.kind === "gate" && one.state === "waiting");
  // The prototype stands beside what it can explain.
  const page = newPrototype(detail.documents);
  const prototype = page ? openAddress(id, page.name, seen) : "";
  const screen = { Decide: review.decisions[at]?.screen, Faults: review.faults.find((one) => one.screen)?.screen }[part as string];
  const beside = Boolean(page) && (part === "Look" || part === "Decide" || Boolean(screen));
  const { phone, show } = usePhone(prototype, beside, now, screen);
  // The next visit goes on here.
  useEffect(() => change({ step: now }), [now]);

  const go = (to: number) => {
    window.location.hash = reviewLink(id, to);
  };
  const goTo = (to: Part, place = 0) => go(steps.findIndex((one) => one.part === to && one.at === place));
  const choose = (choice: number) => change({ decided: { ...picked.decided, [at]: choice } });
  const write = () => {
    flushSync(() => choose(OWN));
    main.current?.querySelector("textarea")?.focus();
  };
  const send = (decision: Omit<Decision, "seen">, title: string, then = "") =>
    decide.mutate({ ...decision, seen }, {
      onSuccess: () => {
        forget(id);
        onSent({ title, about: `${SOON}${then}` });
      },
    });
  const gate = actions.approve ?? "";
  const approve = (text: string) => send({ command: "approve", gate, text }, "Your approval is sent");
  const sendBack = () =>
    send(
      { command: "send-back", gate, agent: whoCorrects(detail, picked), text: message(review, picked) },
      `Sent back with ${many(count, "change")}`,
      " This gate comes back to you when the changes are made.",
    );

  // They work only while the focus is in the step, so they don't get in the way of other tools.
  const keys = (event: KeyboardEvent) => {
    const target = event.target as HTMLElement;
    if (part !== "Decide" || event.ctrlKey || event.metaKey || event.altKey || target.matches("textarea")) return;
    const choices = review.decisions[at]!.choices.length;
    const key = Number(event.key);
    if (key >= 1 && key <= choices + 1) {
      event.preventDefault();
      if (key > choices) write();
      else choose(key - 1);
    } else if (event.key === "Enter" && !target.matches("a, button, summary")) {
      event.preventDefault();
      go(now + 1);
    }
  };

  const view = {
    Look: () => <LookStep id={id} detail={detail} />,
    Decide: () => <DecideStep review={review} at={at} picked={picked} prototype={prototype} onChange={change} onChoose={choose} onWrite={write} />,
    Numbers: () => <NumbersStep review={review} picked={picked} onChange={change} onGo={(place) => goTo("Decide", place)} />,
    Faults: () => <FaultsStep review={review} picked={picked} prototype={prototype} onChange={change} onShow={show} />,
    Details: () => <DetailsStep review={review} picked={picked} onChange={change} />,
    Finish: () => (
      <FinishStep
        detail={detail}
        picked={picked}
        waits={waits}
        onChange={change}
        onGo={goTo}
        onApproveAnyway={() => approve("")}
        onAgain={() => {
          again();
          go(0);
        }}
      />
    ),
  }[part];
  const later = part === "Decide" && !isDecided(picked, at);
  const next = now === 0 ? "Start" : later ? "Decide later" : now === steps.length - 2 ? "See the result" : "Next";
  return (
    <div className="flex min-h-screen flex-col print:block">
      <header className={`border-b border-rule bg-sheet pt-3 pb-1 print:hidden ${SIDES}`}>
        <div className={WIDE}>
          <p className="mb-2 flex flex-wrap items-baseline gap-x-4">
            <a href={runLink(id)} className="text-base font-semibold hover:underline">
              <span aria-hidden="true">← </span><span className="sr-only">Back to </span>{summary.title}
            </a>
            {here && <span className="text-mute">Gate {here.number}: {here.label}</span>}
            {review.decisions.length > 0 && (
              <span className="text-mute sm:ml-auto">{decided} of {many(review.decisions.length, "decision")} made</span>
            )}
          </p>
          <Parts id={id} steps={steps} now={now} />
        </div>
      </header>
      <div ref={main} onKeyDown={keys} className={`flex-1 py-6 lg:py-9 print:p-0 ${SIDES}`}>
        <div className={`${WIDE} print:max-w-none ${beside ? "grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_auto] lg:gap-12" : ""}`}>
          <div key={now} className="step-in min-w-0">{view()}</div>
          {phone}
        </div>
      </div>
      <footer className={`sticky bottom-0 border-t border-rule bg-sheet py-2.5 print:hidden ${SIDES}`}>
        <div className={`space-y-2 ${WIDE}`}>
          <ErrorNote error={decide.error} />
          <div className="flex items-center justify-between gap-3">
            {now > 0 ? <Button look="plain" onClick={() => go(now - 1)}>Back</Button> : <span />}
            {part === "Decide" && (
              <span className="hidden text-sm text-mute lg:block">Keys: 1 to {review.decisions[at]!.choices.length + 1} choose, Enter goes on</span>
            )}
            {part === "Finish" && busy && <span role="status" className="text-sm">The factory is working on this request now.</span>}
            {part !== "Finish" && <Button look={later ? "plain" : "main"} onClick={() => go(now + 1)}>{next}</Button>}
            {part === "Finish" && gate && (
              <Button disabled={waits} onClick={() => (count > 0 ? sendBack() : approve(record(review, picked)))}>
                {decide.isPending ? "Sending…" : count > 0 ? `Send back with ${many(count, "change")}` : `Approve gate ${gate.replace("gate-", "")}`}
              </Button>
            )}
          </div>
        </div>
      </footer>
    </div>
  );
}
