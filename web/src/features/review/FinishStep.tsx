import { useState } from "react";

import type { Detail } from "../../api/types";
import Button, { BUTTON, LOOKS } from "../../components/Button";
import Markdown from "../../components/Markdown";
import Sure from "../../components/Sure";
import { runLink } from "../../router";
import AppTests from "../run/AppTests";
import { LINK } from "./ChangeField";
import { asText, changes, chosen, faultsOf, isDecided, many, message, whoCorrects, type Part, type Picked } from "./picked";
import { copyText, saveText } from "./share";
import Title from "./Title";
import WhyAgain from "./WhyAgain";

interface Row {
  title: string;
  words: string;
  /** What the link to it says. */
  link: string;
  onOpen: () => void;
}

/** What a person chose, with the way back to each of it. */
function Chosen({ title, rows }: { title: string; rows: Row[] }) {
  if (rows.length === 0) return null;
  return (
    <section>
      <h2>{title}</h2>
      <ul className="divide-y divide-rule border-b border-rule">
        {rows.map((row, at) => (
          <li key={at} className="flex items-baseline justify-between gap-4 py-2.5">
            <span className="min-w-0">
              <span className="block text-mute">{row.title}</span>
              <b className="text-base font-semibold">{row.words}</b>
            </span>
            <button type="button" onClick={row.onOpen} aria-label={`${row.link}: ${row.title} ${row.words}`} className={LINK}>{row.link}</button>
          </li>
        ))}
      </ul>
    </section>
  );
}

interface Props {
  detail: Detail;
  picked: Picked;
  /** A decision is on its way, or an agent works on the run. */
  waits: boolean;
  onChange: (part: Partial<Picked>) => void;
  onGo: (part: Part, at?: number) => void;
  /** Approve, although there are changes that nobody makes then. */
  onApproveAnyway: () => void;
  onAgain: () => void;
}

/** Everything that was chosen in one place, and what else can be done with it. */
export default function FinishStep({ detail, picked, waits, onChange, onGo, onApproveAnyway, onAgain }: Props) {
  const { review, actions, summary, app_tests, question } = detail;
  const [said, setSaid] = useState("");
  const orders = changes(review, picked);
  const open = review.decisions.filter((_, at) => !isDecided(picked, at)).length;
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
    return { title: point.title, words: done ? chosen(review, picked, at) : "Not decided yet", link: done ? "Edit" : "Decide", onOpen: () => onGo("Decide", at) };
  });
  const rest = orders
    .filter((one) => one.part !== "Decide" && one.part !== "Finish")
    .map((one): Row => ({ ...one, link: "Edit", onOpen: () => onGo(one.part) }));
  return (
    <>
      <div className="print:hidden">
        <Title about={then}>{title}</Title>
        <div className="grid items-start gap-8 lg:grid-cols-[minmax(0,1fr)_21rem] lg:gap-12">
          <div className="space-y-7">
            <WhyAgain text={question} />
            {app_tests && <AppTests {...app_tests} />}
            <Chosen title="Your decisions" rows={decisions} />
            <Chosen title={decisions.length > 0 ? "Also to change" : "To change"} rows={rest} />
            <label className="block font-semibold">
              Anything else that should change?
              <textarea rows={2} value={picked.more} onChange={(event) => onChange({ more: event.target.value })} className="mt-1 font-normal" />
            </label>
            {orders.length > 0 && (
              <details>
                <summary>The exact text for the agents</summary>
                <p className="mt-2 rounded-xl bg-soft px-4 py-3 whitespace-pre-wrap">{message(review, picked)}</p>
              </details>
            )}
          </div>
          <aside aria-label="More you can do" className="space-y-6 rounded-xl border border-rule bg-sheet p-5">
            {canSendBack && actions.send_back_to.length > 1 && (
              <label className="block font-semibold">
                Who makes the changes?
                <select value={whoCorrects(detail, picked)} onChange={(event) => onChange({ agent: event.target.value })} className="mt-1 font-normal">
                  {actions.send_back_to.map((one) => <option key={one.agent} value={one.agent}>{one.label}</option>)}
                </select>
              </label>
            )}
            <section>
              <h2>Keep a copy</h2>
              <p className="mb-2 text-mute">The whole review with your choices, for you or for a colleague.</p>
              <div className="flex flex-wrap gap-2">
                <Button look="plain" onClick={async () => setSaid((await copyText(text)) ? "Copied." : "This browser doesn't allow it. Save the file instead.")}>Copy</Button>
                <Button look="plain" onClick={() => saveText(`Review ${summary.title}`, text)}>Save as a file</Button>
                <Button look="plain" onClick={() => window.print()}>Print or save as PDF</Button>
              </div>
              <p role="status" className="mt-1">{said}</p>
            </section>
            <section>
              <h2>Not sure yet?</h2>
              <p className="mb-2 text-mute">Your choices stay on this device until you decide. Go on whenever you like.</p>
              <div className="flex flex-wrap gap-2">
                <a href={runLink(summary.id)} className={`${BUTTON} ${LOOKS.plain}`}>Leave it for now</a>
                <Sure label="Start again" then="Then all your choices are gone." yes="Yes, start again" onYes={onAgain} />
              </div>
            </section>
            {canSendBack && (
              <section>
                <h2>Good enough as it is?</h2>
                <p className="mb-2 text-mute">You can also go on without the {many(orders.length, "change")}.</p>
                <Sure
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
      <div className="hidden print:block"><Markdown text={text} /></div>
    </>
  );
}
