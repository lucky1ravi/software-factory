import type { Fault, Review } from "../../api/types";
import Button from "../../components/Button";
import { many } from "../../format";
import Title from "../flow/Title";
import OpenIt from "./OpenIt";
import { faultsOf, type Picked } from "./picked";

interface Props {
  review: Review;
  picked: Picked;
  /** Where the prototype is, or empty if there is none. */
  prototype: string;
  onChange: (part: Partial<Picked>) => void;
  /** Shows a screen in the phone beside this. */
  onShow: (screen: string) => void;
}

/** What a text says, without its signs and the number of the task. */
const plain = (text: string) => text.replace(/^T-\d+: /, "").replace(/[^\p{L}\p{N}]/gu, "").toLowerCase();

/** The reports of a fault as a person reads them. What the agents wrote goes back to the agents. */
const reportsOf = (fault: Fault) => (fault.plain?.length ? fault.plain : fault.texts);

/** Whether the agents' own words say more than the title and the text under it. */
const saysMore = (fault: Fault) => fault.texts.length > 1 || plain(reportsOf(fault)[0]!) !== plain(fault.title + fault.more);

/** Faults that are still in. What the reviewer wants put right is ticked already. */
export default function FaultsStep({ review, picked, prototype, onChange, onShow }: Props) {
  const { fresh, before } = faultsOf(review);
  const all = review.faults.map((fault, at) => ({ fault, at }));
  const old = all.filter(({ fault }) => !fault.new);
  const ticked = old.filter(({ at }) => picked.faults[at]).length;
  const tick = (which: typeof all, on: boolean) =>
    onChange({ faults: { ...picked.faults, ...Object.fromEntries(which.map(({ at }) => [at, on])) } });
  const asked = review.faults.some((fault) => fault.open) ? "The reviewer asked for the ticked ones. " : "";
  const row = ({ fault, at }: { fault: Fault; at: number }) => (
    <li key={fault.texts[0]} className={`rounded-xl border transition-colors ${picked.faults[at] ? "border-primary bg-chosen" : "border-edge/45 bg-sheet"}`}>
      <label className="flex cursor-pointer items-start gap-3.5 px-4 pt-3.5 pb-1">
        <input
          type="checkbox"
          checked={Boolean(picked.faults[at])}
          aria-describedby={fault.more ? `fault-${at}` : undefined}
          onChange={(event) => tick([{ fault, at }], event.target.checked)}
          className="mt-0.5"
        />
        <span className="min-w-0 text-base leading-snug font-semibold">{fault.title}</span>
      </label>
      <div className="space-y-1.5 pr-4 pb-3.5 pl-12">
        {fault.more && <p id={`fault-${at}`} className="text-mute">{fault.more}</p>}
        {prototype && fault.screen && (
          <p>
            <button type="button" onClick={() => onShow(fault.screen)} aria-label={`Show the screen: ${fault.title}`} className="link hidden min-h-6 @4xl/main:inline">
              Show the screen
            </button>
            <OpenIt prototype={prototype} screen={fault.screen} about={fault.title} className="@4xl/main:hidden">See the screen</OpenIt>
          </p>
        )}
        {saysMore(fault) && (
          <details className="group text-sm text-mute">
            <summary>
              {fault.texts.length > 1 ? `Reported ${fault.texts.length} times, in the agents' words` : "In the agent's words"}
              {/* Two faults can look like one to a program, so a person sees this without opening it. */}
              {fault.also.map((words) => <span key={words} className="line-clamp-3 pl-5 group-open:hidden">Also: {words}</span>)}
            </summary>
            {reportsOf(fault).map((text) => <p key={text} className="mt-1 pl-5">{text}</p>)}
          </details>
        )}
      </div>
    </li>
  );
  return (
    <>
      {fresh > 0 ? (
        <Title about={`${asked}What you don't tick stays as it is for now.`}>
          {many(fresh, before > 0 ? "new fault" : "known fault")}. Which should be put right?
        </Title>
      ) : (
        <Title about="Nobody has found anything since the last approval.">No new faults</Title>
      )}
      <div className="space-y-4">
        {fresh > 1 && (
          <div className="flex gap-2">
            <Button look="plain" onClick={() => tick(all.filter(({ fault }) => fault.new), true)}>Tick all</Button>
            <Button look="plain" onClick={() => tick(all.filter(({ fault }) => fault.new), false)}>Tick none</Button>
          </div>
        )}
        {fresh > 0 && <ul className="one-by-one space-y-2.5">{all.filter(({ fault }) => fault.new).map(row)}</ul>}
        {before > 0 && (
          <details>
            <summary>
              <h2 className="inline text-base">{many(before, "fault")} from before</h2>
              {ticked > 0 && <span className="text-mute">, {ticked} to put right</span>}
            </summary>
            <p className="mt-1 mb-3 text-mute">They were known when the last gate was approved. Tick one if it should be put right after all.</p>
            <ul className="space-y-2.5">{old.map(row)}</ul>
          </details>
        )}
      </div>
    </>
  );
}
