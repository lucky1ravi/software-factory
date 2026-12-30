import type { Review } from "../../api/types";
import Choices from "../flow/Choices";
import Title from "../flow/Title";
import OpenIt from "./OpenIt";
import { OWN, type Picked } from "./picked";

interface Props {
  review: Review;
  at: number;
  picked: Picked;
  /** Where the prototype is, or empty if there is none. */
  prototype: string;
  onChange: (part: Partial<Picked>) => void;
  onChoose: (choice: number) => void;
}

/** One question: what happens now, why it matters, and what else is possible. */
export default function DecideStep({ review, at, picked, prototype, onChange, onChoose }: Props) {
  const point = review.decisions[at]!;
  const pick = picked.decided[at];
  return (
    <>
      <Title>{point.title}</Title>
      <dl className="mb-5 grid max-w-3xl gap-x-5 rounded-xl bg-soft px-4 py-3 text-base sm:grid-cols-[max-content_minmax(0,1fr)] sm:gap-y-1.5">
        <dt className="text-sm leading-6 font-semibold text-mute">How it is now</dt>
        <dd className="font-medium max-sm:mb-2">{point.now}</dd>
        <dt className="text-sm leading-6 font-semibold text-mute">Why it matters</dt>
        <dd>{point.why}</dd>
      </dl>
      <Choices
        legend={point.title}
        options={point.choices.map((one, place) => ({ name: one.choice, means: one.means, chosen: pick === place }))}
        onChoose={onChoose}
        own={{
          chosen: pick === OWN,
          value: picked.own[at] ?? "",
          label: "What should it be?",
          hint: "What should it be?",
          onChange: (text) => onChange({ own: { ...picked.own, [at]: text } }),
        }}
      />
      {/* On a wide screen the phone stands beside this. */}
      {prototype && point.screen && (
        <p className="mt-5 @4xl/main:hidden"><OpenIt prototype={prototype} screen={point.screen}>See it in the prototype</OpenIt></p>
      )}
    </>
  );
}
