import type { Review } from "../../api/types";
import ChangeField, { LINK, put } from "./ChangeField";
import { chosen, type Picked } from "./picked";
import Title from "./Title";

interface Props {
  review: Review;
  picked: Picked;
  onChange: (part: Partial<Picked>) => void;
  onGo: (decision: number) => void;
}

/** What the product has to reach. A number that a decision settles leads there. */
export default function NumbersStep({ review, picked, onChange, onGo }: Props) {
  return (
    <>
      <Title about="The product is built and tested for them. Change only what is wrong.">Are these numbers right?</Title>
      <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {review.targets.map(({ topic, target, measured, assumed }, at) => {
          const decision = review.decisions.findIndex((point) => point.about.includes(topic));
          const value = picked.numbers[at];
          return (
            // A topic can have two targets, such as staff and visitors, so the place counts.
            <li key={at} className={`rounded-xl border-2 p-4 ${value === undefined ? "border-rule bg-sheet" : "border-primary bg-chosen"}`}>
              <h2 className="text-base text-mute">
                {topic}
                {!assumed && <span className="ml-2 text-sm text-ok">You said this</span>}
              </h2>
              <p className="my-1 text-xl leading-snug font-semibold">{target}</p>
              <p className="mb-2 text-sm text-mute">Checked by: {measured}</p>
              {decision >= 0 ? (
                <button type="button" onClick={() => onGo(decision)} className={LINK}>
                  {chosen(review, picked, decision)
                    ? `You decided: ${chosen(review, picked, decision)}`
                    : `See decision ${decision + 1}: ${review.decisions[decision]!.title}`}
                </button>
              ) : (
                <ChangeField
                  about={`${topic}, ${target}`}
                  value={value}
                  onChange={(next) => onChange({ numbers: put(picked.numbers, String(at), next) })}
                />
              )}
            </li>
          );
        })}
      </ul>
    </>
  );
}
