import type { Review } from "../../api/types";
import ChangeField, { put } from "./ChangeField";
import { many, rulesOf, type Picked } from "./picked";
import Title from "./Title";

interface Props {
  review: Review;
  picked: Picked;
  onChange: (part: Partial<Picked>) => void;
}

/** The small rules by theme, closed. A person opens what interests them. */
export default function DetailsStep({ review, picked, onChange }: Props) {
  const { points, rules } = rulesOf(review);
  const small = `${many(rules, "small rule")}, already filled in`;
  const check = many(points, "point to check", "points to check");
  return (
    <>
      <Title about="Nobody told the agents these, so they chose. You can go on, or open what you care about.">
        {points === 0 ? small : rules === 0 ? check : `${check}, and ${many(rules, "small rule")}`}
      </Title>
      <div className="max-w-4xl space-y-2.5">
        {review.themes.map((theme) => {
          const changed = theme.rules.filter((rule) => picked.rules[rule.text]?.trim()).length;
          return (
            <details key={theme.title} open={theme.undecided} className="rounded-xl border-2 border-rule bg-sheet">
              <summary className="px-4 py-3">
                <h2 className="inline text-base">{theme.title}</h2>{" "}
                <span className="text-mute">{theme.rules.length}{changed > 0 && `, ${changed} to change`}</span>
                <span className="block text-mute">{theme.about}</span>
              </summary>
              <ul>
                {theme.rules.map((rule) => (
                  <li key={rule.text} className={`border-t border-rule px-4 py-3 ${picked.rules[rule.text] === undefined ? "" : "bg-chosen"}`}>
                    {rule.title && <h3>{rule.title}</h3>}
                    {rule.parts.length > 1 ? (
                      <ul className="mb-1 max-w-[80ch] list-disc pl-5">{rule.parts.map((part) => <li key={part}>{part}</li>)}</ul>
                    ) : (
                      <p className="mb-1 max-w-[80ch]">{rule.parts[0]}</p>
                    )}
                    <ChangeField
                      about={rule.title || rule.parts[0] || rule.text}
                      value={picked.rules[rule.text]}
                      onChange={(next) => onChange({ rules: put(picked.rules, rule.text, next) })}
                    />
                  </li>
                ))}
              </ul>
            </details>
          );
        })}
      </div>
    </>
  );
}
