import { useState } from "react";

import type { Detail } from "../../api/types";
import Button, { BUTTON, LOOKS } from "../../components/Button";
import Icon from "../../components/Icon";
import Markdown from "../../components/Markdown";
import Sure from "../../components/Sure";
import { many } from "../../format";
import { reviewLink, runLink } from "../../router";
import Rows, { type Row } from "../flow/Rows";
import Title from "../flow/Title";
import AppTests from "../run/AppTests";
import { answered, asksOf, asText, changes, chosen, faultsOf, isAnswered, isDecided, message, placeOf, whoCorrects, type Picked } from "./picked";
import { copyText, saveText } from "./share";
import WhyAgain from "./WhyAgain";

interface Props {
  detail: Detail;
  picked: Picked;
  /** A decision is on its way, or an agent works on the run. */
  waits: boolean;
  onChange: (part: Partial<Picked>) => void;
  /** Approve, although there are changes that nobody makes then. */
  onApproveAnyway: () => void;
  onAgain: () => void;
}

const SMALL = "text-sm text-mute";

/** Everything that was chosen in one place, and what else can be done with it. */
export default function FinishStep({ detail, picked, waits, onChange, onApproveAnyway, onAgain }: Props) {
  const { review, actions, summary, app_tests, question } = detail;
  const [said, setSaid] = useState("");
  const orders = changes(review, picked);
  const asks = asksOf(review);
  const open = review.decisions.filter((_, at) => !isDecided(picked, at)).length + asks.filter((_, at) => !isAnswered(picked, at)).length;
  const text = asText(detail, picked);
  const canSendBack = Boolean(actions.approve) && orders.length > 0;

  const does = detail.why?.choices.find((one) => one.name.startsWith("Approve"))?.does ?? "The work goes on.";
  const stay = review.faults.filter((fault, at) => fault.new && !picked.faults[at]).length;
  let title = "Nothing to change. Ready to approve";
  let then = `When you approve, ${does.charAt(0).toLowerCase()}${does.slice(1)}`;
  if (stay > 0) then += ` ${many(stay, faultsOf(review).before > 0 ? "new fault" : "known fault")} ${stay === 1 ? "stays" : "stay"} in for now.`;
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
  const decisions = review.decisions.map((point, at): Row => {
    const done = isDecided(picked, at);
    return {
      title: point.title,
      words: done ? chosen(review, picked, at) : "Not decided yet",
      href: reviewLink(summary.id, placeOf(review, "Decide", at)),
      link: done ? "Change" : "Decide",
    };
  });
  // What a person said about a standard feature is a decision like the others.
  const features = asks.map((ask, at): Row => {
    const done = isAnswered(picked, at);
    return {
      title: ask.title || ask.name,
      words: done ? answered(review, picked, at) : "Not decided yet",
      href: reviewLink(summary.id, placeOf(review, "Basic", at)),
      link: done ? "Change" : "Decide",
    };
  });
  // The decisions have their own list, and what a person writes here stands in its field.
  const rest = orders
    .filter((one) => one.part !== "Decide" && one.part !== "Basic" && one.part !== "Finish")
    .map((one): Row => ({ title: one.title, words: one.words, href: reviewLink(summary.id, placeOf(review, one.part)), link: "Change" }));
  return (
    <>
      <div className="print:hidden">
        <Title about={then}>{title}</Title>
        <div className="grid items-start gap-8 @min-[66rem]/main:grid-cols-[minmax(0,1fr)_18rem]">
          <div className="one-by-one space-y-6">
            <WhyAgain text={question} />
            {app_tests && <AppTests {...app_tests} />}
            <Rows title="Your decisions" rows={[...decisions, ...features]} />
            <Rows title={decisions.length + features.length > 0 ? "Also to change" : "To change"} rows={rest} />
            <label className="block font-semibold">
              Anything else that should change?
              <textarea rows={2} value={picked.more} onChange={(event) => onChange({ more: event.target.value })} className="mt-1 font-normal" />
            </label>
            {canSendBack && actions.send_back_to.length > 1 && (
              <label className="block font-semibold">
                Who makes the changes?
                <select value={whoCorrects(detail, picked)} onChange={(event) => onChange({ agent: event.target.value })} className="mt-1 font-normal">
                  {actions.send_back_to.map((one) => <option key={one.agent} value={one.agent}>{one.label}</option>)}
                </select>
              </label>
            )}
            {orders.length > 0 && (
              <details>
                <summary className="font-semibold">The exact text for the agents</summary>
                <p className="mt-2 rounded-xl bg-soft px-4 py-3 whitespace-pre-wrap">{message(review, picked)}</p>
              </details>
            )}
          </div>
          <aside aria-label="More you can do" className="space-y-5 rounded-xl bg-soft p-4">
            <section className="space-y-2">
              <h2 className="text-base">Keep a copy</h2>
              <p className={SMALL}>The whole review with your choices, for you or for a colleague.</p>
              <div className="flex flex-wrap gap-2">
                <Button look="plain" onClick={async () => setSaid((await copyText(text)) ? "Copied." : "This browser doesn't allow it. Save the file instead.")}><Icon name="copy" size={18} /> Copy</Button>
                <Button look="plain" onClick={() => saveText(`Review ${summary.title}`, text)}><Icon name="download" size={18} /> Save as a file</Button>
                <Button look="plain" onClick={() => window.print()}><Icon name="print" size={18} /> Print or save as PDF</Button>
              </div>
              <p role="status" className="empty:hidden">{said}</p>
            </section>
            <section className="space-y-2">
              <h2 className="text-base">Not sure yet?</h2>
              <p className={SMALL}>Your choices stay on this device until you decide. Go on whenever you like.</p>
              <div className="flex flex-wrap gap-2">
                <a href={runLink(summary.id)} className={`${BUTTON} ${LOOKS.plain}`}><Icon name="clock" size={18} /> Leave it for now</a>
                <Sure icon="again" label="Start again" then="Then all your choices are gone." yes="Yes, start again" onYes={onAgain} />
              </div>
            </section>
            {canSendBack && (
              <section className="space-y-2">
                <h2 className="text-base">Good enough as it is?</h2>
                <p className={SMALL}>You can also go on without the {many(orders.length, "change")}.</p>
                <Sure
                  icon="check"
                  label="Approve without the changes"
                  then={`Then nobody makes the ${many(orders.length, "change")}, and the work goes on as it is now.`}
                  yes="Yes, approve it as it is"
                  disabled={waits}
                  onYes={onApproveAnyway}
                />
              </section>
            )}
          </aside>
        </div>
      </div>
      {/* On paper there is the text alone, with all of its lists. */}
      <div className="reading hidden print:block"><Markdown text={text} /></div>
    </>
  );
}
