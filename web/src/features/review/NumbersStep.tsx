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

// What nobody said needs a closer look, so it comes first.
const GROUPS = [
  { title: "Nobody said these, so the agents chose", assumed: true },
  { title: "You said these", assumed: false },
];

/** What the product has to reach. A number that a decision is about leads there too. */
export default function NumbersStep({ review, picked, onChange, onGo }: Props) {
  // A topic can have two targets, such as staff and visitors, so the place counts.
  const all = review.targets.map((target, at) => ({ ...target, at }));
  const card = ({ topic, target, measured, note, at }: (typeof all)[number]) => {
    const decision = review.decisions.findIndex((point) => point.about.includes(topic));
    const value = picked.numbers[at];
    return (
      <li key={at} className={`rounded-xl border-2 p-4 ${value === undefined ? "border-rule bg-sheet" : "border-primary bg-chosen"}`}>
        <h3 className="text-base text-mute">{topic}</h3>
        <p className="my-1 text-xl leading-snug font-semibold">{target}</p>
        {note && <p className="mb-1 text-sm">Assumed: {note}</p>}
        <p className="mb-2 text-sm text-mute">Checked by: {measured}</p>
        {decision >= 0 && (
          <button type="button" onClick={() => onGo(decision)} className={`mb-1 block ${LINK}`}>
            {chosen(review, picked, decision)
              ? `You decided: ${chosen(review, picked, decision)}`
              : `See decision ${decision + 1}: ${review.decisions[decision]!.title}`}
          </button>
        )}
        <ChangeField
          about={`${topic}, ${target}`}
          value={value}
          onChange={(next) => onChange({ numbers: put(picked.numbers, String(at), next) })}
        />
      </li>
    );
  };
  return (
    <>
      <Title about="The product is built and tested for them. Change only what is wrong.">Are these numbers right?</Title>
      <div className="space-y-6">
        {GROUPS.map(({ title, assumed }) => {
          const group = all.filter((one) => one.assumed === assumed);
          if (group.length === 0) return null;
          return (
            <section key={title}>
              <h2 className="mb-2">{title}</h2>
              <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{group.map(card)}</ul>
            </section>
          );
        })}
      </div>
    </>
  );
}
