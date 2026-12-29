import { useState } from "react";

import type { Detail } from "../../api/types";
import Button from "../../components/Button";
import Markdown from "../../components/Markdown";
import Sure from "../../components/Sure";
import { LINK } from "./ChangeField";
import { asText, changes, chosen, isDecided, many, whoCorrects, type Picked } from "./picked";
import { copyText, saveText } from "./share";
import Title from "./Title";

interface Props {
  detail: Detail;
  picked: Picked;
  /** A decision is on its way, or an agent works on the run. */
  waits: boolean;
  onChange: (part: Partial<Picked>) => void;
  onGo: (decision: number) => void;
  /** Approve, although there are changes that nobody makes then. */
  onApproveAnyway: () => void;
  onAgain: () => void;
}

/** Everything that was chosen in one place, and what else can be done with it. */
export default function FinishStep({ detail, picked, waits, onChange, onGo, onApproveAnyway, onAgain }: Props) {
  const { review, actions, summary } = detail;
  const [said, setSaid] = useState("");
  const orders = changes(review, picked);
  const open = review.decisions.filter((_, at) => !isDecided(picked, at)).length;
  const text = asText(detail, picked);

  let title = "Nothing to change. Ready to approve";
  let then = "If you approve, the factory goes on to the next step.";
  if (orders.length > 0) {
    title = `${many(orders.length, "thing")} to change, then it comes back to you`;
    then = "The agents make these changes, and you see this gate once more.";
  }
  if (open > 0) {
    title = `${many(open, "decision")} ${open === 1 ? "is" : "are"} still open`;
    then = `What you leave open stays as it is now. ${then}`;
  }
  if (!actions.approve) {
    title = "Your review";
    then = "You can't decide at this gate. Copy or save your review, and give it to someone who can.";
  }
  return (
    <>
      <div className="print:hidden">
        <Title about={then}>{title}</Title>
        <div className="space-y-7">
          {review.decisions.length > 0 && (
            <section aria-labelledby="decided">
              <h2 id="decided">Your decisions</h2>
              <ul className="divide-y divide-rule border-b border-rule">
                {review.decisions.map((point, at) => (
                  <li key={point.title} className="flex items-baseline justify-between gap-4 py-2.5">
                    <span className="min-w-0">
                      <span className="block text-mute">{point.title}</span>
                      <b className="text-base font-semibold">{chosen(review, picked, at) || "Not decided"}</b>
                    </span>
                    <button type="button" onClick={() => onGo(at)} aria-label={`Edit: ${point.title}`} className={LINK}>Edit</button>
                  </li>
                ))}
              </ul>
            </section>
          )}
          {orders.length > 0 && (
            <section aria-labelledby="orders">
              <h2 id="orders">What the agents get</h2>
              <ol className="mt-2 list-decimal space-y-1.5 rounded-xl bg-soft py-3 pr-4 pl-9">
                {orders.map((order) => <li key={order}>{order}</li>)}
              </ol>
            </section>
          )}
          <label className="block font-semibold">
            Anything else that should change?
            <textarea rows={2} value={picked.more} onChange={(event) => onChange({ more: event.target.value })} className="mt-1 font-normal" />
          </label>
          {actions.approve && orders.length > 0 && (
            <div className="flex flex-wrap items-end gap-4">
              {actions.send_back_to.length > 1 && (
                <label className="block w-full max-w-md font-semibold">
                  Who should change it?
                  <select value={whoCorrects(detail, picked)} onChange={(event) => onChange({ agent: event.target.value })} className="mt-1 font-normal">
                    {actions.send_back_to.map((one) => <option key={one.agent} value={one.agent}>{one.label}</option>)}
                  </select>
                </label>
              )}
              <Sure
                label="Approve without the changes"
                then={`Then nobody makes the ${many(orders.length, "change")}, and the work goes on as it is now.`}
                yes="Yes, approve it as it is"
                disabled={waits}
                onYes={onApproveAnyway}
              />
            </div>
          )}
          <section aria-labelledby="keep">
            <h2 id="keep">Keep it, or give it to a colleague</h2>
            <p className="text-mute">Everything in this review, with your choices. They also stay on this device until you decide.</p>
            <div className="mt-2 flex flex-wrap items-center gap-3">
              <Button look="plain" onClick={async () => setSaid((await copyText(text)) ? "Copied." : "This browser doesn't allow it. Save the file instead.")}>Copy</Button>
              <Button look="plain" onClick={() => saveText(`Review ${summary.title}`, text)}>Save as a file</Button>
              <Button look="plain" onClick={() => window.print()}>Print or save as PDF</Button>
              <span role="status">{said}</span>
            </div>
          </section>
          <Sure label="Start again" then="Then all your choices are gone." yes="Yes, start again" onYes={onAgain} />
        </div>
      </div>
      {/* On paper there is the text alone, with all of its lists. */}
      <div className="hidden print:block"><Markdown text={text} /></div>
    </>
  );
}
