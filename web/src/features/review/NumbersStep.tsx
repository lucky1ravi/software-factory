import type { Review } from "../../api/types";
import Icon, { type IconName } from "../../components/Icon";
import Title from "../flow/Title";
import ChangeField, { put } from "./ChangeField";
import { chosen, type Picked } from "./picked";

interface Props {
  review: Review;
  picked: Picked;
  onChange: (part: Partial<Picked>) => void;
  /** Where a decision is made. */
  linkTo: (decision: number) => string;
}

// What nobody said needs a closer look, so it comes first.
const GROUPS = [
  { title: "Nobody said these, so the agents chose", assumed: true },
  { title: "You said these", assumed: false },
];

/** A picture for what a number is about, by the words that analysts use. */
const ICONS: [RegExp, IconName][] = [
  [/busiest|peak/i, "activity"],
  [/grow/i, "growth"],
  [/speed|fast/i, "gauge"],
  [/down/i, "power"],
  [/law/i, "law"],
  [/kept|keep/i, "archive"],
  [/device|browser/i, "phone"],
  [/data|privacy/i, "shield"],
  [/user|people/i, "people"],
];

const iconOf = (topic: string) => ICONS.find(([words]) => words.test(topic))?.[1] ?? "clock";

/** What the product has to reach. A number that a decision is about leads there too. */
export default function NumbersStep({ review, picked, onChange, linkTo }: Props) {
  // A topic can have two targets, such as staff and visitors, so the place counts.
  const all = review.targets.map((target, at) => ({ ...target, at }));
  const row = ({ topic, target, measured, note, at }: (typeof all)[number]) => {
    const decision = review.decisions.findIndex((point) => point.about.includes(topic));
    const value = picked.numbers[at];
    return (
      <li key={at} className={`flex gap-3.5 px-4 py-3.5 transition-colors first:rounded-t-xl last:rounded-b-xl ${value === undefined ? "" : "bg-chosen"}`}>
        <span className="mt-0.5 grid size-9 shrink-0 place-items-center rounded-lg bg-soft text-mute"><Icon name={iconOf(topic)} /></span>
        <div className="min-w-0 flex-1">
          <ChangeField
            about={`${topic}, ${target}`}
            value={value}
            onChange={(next) => onChange({ numbers: put(picked.numbers, String(at), next) })}
          >
            <h3 className="text-sm text-mute">{topic}</h3>
            <p className="text-base leading-snug font-semibold first-letter:uppercase">{target}</p>
            {note && <p className="text-sm">Assumed: {note}</p>}
            <p className="text-sm text-mute">Checked by: {measured}</p>
          </ChangeField>
          {decision >= 0 && (
            <a href={linkTo(decision)} className="link mt-1 inline-block text-sm">
              {chosen(review, picked, decision)
                ? `You decided: ${chosen(review, picked, decision)}`
                : `See decision ${decision + 1}: ${review.decisions[decision]!.title}`}
            </a>
          )}
        </div>
      </li>
    );
  };
  return (
    <>
      <Title about="The product is built and tested for them. Change only what is wrong.">Are these numbers right?</Title>
      <div className="one-by-one max-w-4xl space-y-6">
        {GROUPS.map(({ title, assumed }) => {
          const group = all.filter((one) => one.assumed === assumed);
          if (group.length === 0) return null;
          return (
            <section key={title}>
              <h2 className="mb-2 text-base">{title}</h2>
              <ul className="divide-y divide-rule rounded-xl border border-rule">{group.map(row)}</ul>
            </section>
          );
        })}
      </div>
    </>
  );
}
