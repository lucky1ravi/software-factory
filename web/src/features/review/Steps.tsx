import { useEffect, useState } from "react";

import { useDecide } from "../../api/queries";
import type { Decision, Detail } from "../../api/types";
import Button from "../../components/Button";
import Icon from "../../components/Icon";
import { many } from "../../format";
import { reviewLink } from "../../router";
import Flow, { type Stop } from "../flow/Flow";
import { useChoices } from "../flow/useChoices";
import type { End } from "../flow/useEnd";
import LookUp from "../run/LookUp";
import { newPrototype, openAddress } from "../run/prototype";
import DecideStep from "./DecideStep";
import DetailsStep from "./DetailsStep";
import FaultsStep from "./FaultsStep";
import FinishStep from "./FinishStep";
import LookStep from "./LookStep";
import NumbersStep from "./NumbersStep";
import { changes, faultsOf, isDecided, message, OWN, placeOf, record, rulesOf, start, stepsOf, whoCorrects, type Part } from "./picked";
import { approved, reviewOf, sentBack } from "./ReviewPage";
import { usePhone } from "./usePhone";

interface Props {
  detail: Detail;
  busy: boolean;
  step: number | null;
  onSent: (end: End) => void;
}

/** The review itself: where you are, one thing to look at, and the way on. */
export default function Steps({ detail, busy, step, onSent }: Props) {
  const { review, summary, seen, actions } = detail;
  const { id } = summary;
  const { picked, change, visit, again } = useChoices(reviewOf(id), summary.since ?? "", () => start(review));
  const decide = useDecide(summary);
  // What is open beside the review: a document by its name, or "" for the search.
  const [reading, setReading] = useState<string | null>(null);
  const steps = stepsOf(review);
  const last = steps.length - 1;
  const now = Math.min(step ?? picked.step, last);
  const { part, at } = steps[now]!;
  const waits = decide.isPending || busy;
  const orders = changes(review, picked);
  const count = orders.length;
  const point = part === "Decide" ? review.decisions[at] : undefined;
  const here = detail.steps.find((one) => one.kind === "gate" && one.state === "waiting");
  // The prototype stands beside what it can explain.
  const page = newPrototype(detail.documents);
  const prototype = page ? openAddress(id, page.name, seen) : "";
  const screen = point?.screen ?? (part === "Faults" ? review.faults.find((one) => one.screen)?.screen : undefined);
  const beside = Boolean(page) && (part === "Look" || part === "Decide" || Boolean(screen));
  const { phone, show } = usePhone(prototype, beside, now, screen);
  useEffect(() => visit(now), [now]);

  const choose = (choice: number) => change({ decided: { ...picked.decided, [at]: choice === point?.choices.length ? OWN : choice } });
  const send = (decision: Omit<Decision, "seen">, end: End) => decide.mutate({ ...decision, seen }, { onSuccess: () => onSent(end) });
  const gate = actions.approve ?? "";
  const approve = (text: string) => send({ command: "approve", gate, text }, approved(detail));
  const sendBack = () => {
    const agent = whoCorrects(detail, picked);
    send({ command: "send-back", gate, agent, text: message(review, picked) }, sentBack(detail, `Sent back with ${many(count, "change")}`, agent));
  };

  const { points, rules } = rulesOf(review);
  const { fresh, before } = faultsOf(review);
  const names: Record<Part, { label: string; count?: number }> = {
    Look: { label: page ? "Try the prototype" : "What it is about" },
    Decide: { label: "" },
    Numbers: { label: "Numbers", count: review.targets.length },
    Faults: { label: before === 0 ? "Known faults" : fresh > 0 ? "New faults" : "Faults from before", count: fresh || before },
    Details: { label: points > 0 ? "Points to check" : "Small rules", count: points + rules },
    Finish: { label: "Your decision" },
  };
  const stops = steps.map((one, place): Stop => {
    const changed = orders.some((order) => order.part === one.part && order.at === one.at);
    const looked = one.part === "Decide" ? isDecided(picked, one.at) : picked.seen.includes(place);
    return {
      ...names[one.part],
      ...(one.part === "Decide" && { label: review.decisions[one.at]!.title }),
      href: reviewLink(id, place),
      state: !looked ? "open" : changed ? "changed" : "done",
    };
  });
  const decided = review.decisions.filter((_, place) => isDecided(picked, place)).length;

  const view = {
    Look: () => <LookStep id={id} detail={detail} onOpen={setReading} />,
    Decide: () => <DecideStep review={review} at={at} picked={picked} prototype={prototype} onChange={change} onChoose={choose} />,
    Numbers: () => <NumbersStep review={review} picked={picked} onChange={change} linkTo={(place) => reviewLink(id, placeOf(review, "Decide", place))} />,
    Faults: () => <FaultsStep review={review} picked={picked} prototype={prototype} onChange={change} onShow={show} />,
    Details: () => <DetailsStep review={review} picked={picked} onChange={change} />,
    Finish: () => (
      <FinishStep
        detail={detail}
        picked={picked}
        waits={waits}
        onChange={change}
        onApproveAnyway={() => approve(record(review, picked, true))}
        onAgain={() => {
          again();
          window.location.hash = reviewLink(id, 0);
        }}
      />
    ),
  }[part];
  const later = Boolean(point) && !isDecided(picked, at);
  return (
    <>
      <Flow
        label="Parts of the review"
        head={
          <>
            <p className="font-semibold">{here ? `Gate ${here.number}: ${here.label}` : "Review"}</p>
            {review.decisions.length > 0 && <p className="text-sm text-mute">{decided} of {many(review.decisions.length, "decision")} made</p>}
          </>
        }
        stops={stops}
        now={now}
        where={point ? `Decision ${at + 1} of ${review.decisions.length}` : `Step ${now + 1} of ${steps.length}: ${stops[now]!.label}`}
        tools={
          <Button look="quiet" onClick={() => setReading("")}>
            <Icon name="search" size={18} />
            <span className="max-sm:sr-only">Look something up</span>
          </Button>
        }
        beside={phone}
        next={now === 0 ? "Start" : later ? "Decide later" : now === last - 1 ? "See the result" : "Next"}
        later={later}
        choices={point ? point.choices.length + 1 : 0}
        onChoose={choose}
        error={decide.error}
        action={
          part === "Finish" && gate && (
            <>
              {busy && <span role="status" className="text-sm">The factory is working on this request now.</span>}
              <Button disabled={waits} onClick={() => (count > 0 ? sendBack() : approve(record(review, picked)))}>
                <Icon name={count > 0 ? "sendBack" : "check"} size={18} />
                {decide.isPending ? "Sending…" : count > 0 ? `Send back with ${many(count, "change")}` : `Approve gate ${gate.replace("gate-", "")}`}
              </Button>
            </>
          )
        }
      >
        {view()}
      </Flow>
      {reading !== null && <LookUp detail={detail} file={reading} onClose={() => setReading(null)} />}
    </>
  );
}
