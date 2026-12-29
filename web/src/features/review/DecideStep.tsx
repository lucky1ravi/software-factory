import type { Review } from "../../api/types";
import OpenIt from "./OpenIt";
import { OWN, type Picked } from "./picked";
import Title from "./Title";

interface Props {
  review: Review;
  at: number;
  picked: Picked;
  /** Where the prototype is, or empty if there is none. */
  prototype: string;
  onChange: (part: Partial<Picked>) => void;
  onChoose: (choice: number) => void;
  /** They want to say it in their own words, so they can type at once. */
  onWrite: () => void;
}

const CHOICE =
  "flex cursor-pointer items-start gap-3.5 rounded-xl border-2 border-rule bg-sheet px-4 py-3 hover:border-primary has-checked:border-primary has-checked:bg-chosen has-focus-visible:outline-3 has-focus-visible:outline-offset-2 has-focus-visible:outline-primary";
const NUMBER =
  "grid size-7 shrink-0 place-items-center rounded-md border-2 border-rule text-sm font-semibold peer-checked:border-primary peer-checked:bg-primary peer-checked:text-primaryink";

/** One question: what happens now, why it matters, and what else is possible. */
export default function DecideStep({ review, at, picked, prototype, onChange, onChoose, onWrite }: Props) {
  const point = review.decisions[at]!;
  const pick = picked.decided[at];
  const options = [
    ...point.choices.map((one, place) => ({ place, name: one.choice, means: one.means })),
    { place: OWN, name: "Something else", means: "Say it in your own words" },
  ];
  return (
    <>
      <p className="mb-1 text-mute">Decision {at + 1} of {review.decisions.length}</p>
      <Title>{point.title}</Title>
      <p className="mb-3 max-w-[62ch] text-lg"><b>Now:</b> {point.now}</p>
      <p className="mb-5 max-w-[62ch] border-l-4 border-rule pl-3.5 text-base text-mute">{point.why}</p>
      <fieldset className="space-y-2.5">
        <legend className="sr-only">{point.title}</legend>
        {options.map(({ place, name, means }, number) => (
          <label
            key={place}
            className={CHOICE}
            onClick={(event) => {
              // A click on the words goes on to the field. The arrow keys act on the
              // button itself, and pass over this choice.
              if (place !== OWN || event.target instanceof HTMLInputElement) return;
              event.preventDefault();
              onWrite();
            }}
          >
            <input type="radio" name={`decision-${at}`} checked={pick === place} onChange={() => onChoose(place)} className="peer sr-only" />
            <span aria-hidden="true" className={NUMBER}>{number + 1}</span>
            <span className="min-w-0">
              <span className="block text-base font-semibold">{name}</span>
              {means && <span className="block text-mute">{means}</span>}
            </span>
          </label>
        ))}
      </fieldset>
      {pick === OWN && (
        <label className="mt-4 block text-base font-semibold">
          What should it be?
          <textarea
            rows={3}
            value={picked.own[at] ?? ""}
            onChange={(event) => onChange({ own: { ...picked.own, [at]: event.target.value } })}
            className="mt-1 font-normal"
          />
        </label>
      )}
      {/* On a wide screen the phone stands beside this. */}
      {prototype && point.screen && (
        <OpenIt prototype={prototype} screen={point.screen} className="mt-5 inline-block lg:hidden">See it in the prototype</OpenIt>
      )}
    </>
  );
}
