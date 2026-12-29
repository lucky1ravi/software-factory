import type { Review } from "../../api/types";
import Button from "../../components/Button";
import { many, type Picked } from "./picked";
import Title from "./Title";

interface Props {
  review: Review;
  picked: Picked;
  onChange: (part: Partial<Picked>) => void;
}

/** Faults that are still in. What the reviewer wants put right is ticked already. */
export default function FaultsStep({ review: { faults }, picked, onChange }: Props) {
  const all = (ticked: boolean) => onChange({ faults: Object.fromEntries(faults.map((_, at) => [at, ticked])) });
  const asked = faults.some((fault) => fault.open);
  return (
    <>
      <Title about={`Tick what the agents should put right.${asked ? " What the reviewer asked for is ticked already." : " What you leave stays as it is for now."}`}>
        {many(faults.length, "known fault")}. Which should go?
      </Title>
      {faults.length > 1 && (
        <div className="mb-3 flex gap-2">
          <Button look="plain" onClick={() => all(true)}>Tick all</Button>
          <Button look="plain" onClick={() => all(false)}>Tick none</Button>
        </div>
      )}
      <ul className="space-y-2.5">
        {faults.map((fault, at) => (
          <li key={fault.texts[0]} className={`rounded-xl border-2 px-4 py-3 ${picked.faults[at] ? "border-primary bg-chosen" : "border-rule bg-sheet"}`}>
            <label className="flex cursor-pointer items-start gap-3.5">
              <input
                type="checkbox"
                checked={Boolean(picked.faults[at])}
                aria-describedby={fault.more ? `fault-${at}` : undefined}
                onChange={(event) => onChange({ faults: { ...picked.faults, [at]: event.target.checked } })}
                className="mt-0.5 size-5 shrink-0"
              />
              <span className="min-w-0 text-base font-semibold">{fault.title}</span>
            </label>
            <div className="ml-8.5 text-mute">
              {fault.more && <p id={`fault-${at}`} className="max-w-[80ch]">{fault.more}</p>}
              <details className="mt-1 text-sm">
                <summary>{fault.texts.length > 1 ? `Reported ${fault.texts.length} times, in the agents' words` : "In the agent's words"}</summary>
                {fault.texts.map((text) => <p key={text} className="mt-1">{text}</p>)}
              </details>
            </div>
          </li>
        ))}
      </ul>
    </>
  );
}
