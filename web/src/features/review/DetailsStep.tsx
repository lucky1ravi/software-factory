import { useState } from "react";

import type { Review, Rule } from "../../api/types";
import ChangeField, { put } from "./ChangeField";
import { many, rulesOf, type Picked } from "./picked";
import Title from "./Title";

interface Props {
  review: Review;
  picked: Picked;
  onChange: (part: Partial<Picked>) => void;
}

/** With more rules than this, a person searches, and opens only what they care about. */
const LONG = 12;

/** The rules that belong to one requirement, so that its name stands there once. */
function byTitle(rules: Rule[]): { title: string; rules: Rule[] }[] {
  const groups: { title: string; rules: Rule[] }[] = [];
  for (const rule of rules) {
    const last = groups.at(-1);
    if (last && rule.title && last.title === rule.title) last.rules.push(rule);
    else groups.push({ title: rule.title, rules: [rule] });
  }
  return groups;
}

/** The small rules by theme. A person opens what interests them. */
export default function DetailsStep({ review, picked, onChange }: Props) {
  const [wanted, setWanted] = useState("");
  const { points, rules } = rulesOf(review);
  const small = `${many(rules, "small rule")}, already filled in`;
  const check = many(points, "point to check", "points to check");
  let about = "Nobody told the agents these, so they chose. You can go on, or open what you care about.";
  if (points > 0) about = `Read ${points === 1 ? "this" : "these"} before you decide.`;
  if (points > 0 && rules > 0) about = "Read the points first. The agents chose the small rules, so open only what you care about.";
  const word = wanted.trim().toLowerCase();
  const themes = review.themes
    .map((theme) => ({ ...theme, rules: theme.rules.filter((rule) => rule.text.toLowerCase().includes(word)) }))
    .filter((theme) => theme.rules.length > 0);
  const found = themes.reduce((sum, theme) => sum + theme.rules.length, 0);
  // A single group has nothing beside it, so there is no reason to close it.
  const open = word !== "" || review.themes.length === 1;
  const changed = (some: Rule[]) => some.filter((rule) => picked.rules[rule.text]?.trim()).length;
  const one = (rule: Rule, remark: boolean) => (
    <div key={rule.text} className={`px-4 py-2 ${picked.rules[rule.text] === undefined ? "" : "bg-chosen"}`}>
      {rule.parts.length > 1 ? (
        <ul className="mb-1 max-w-[80ch] list-disc pl-5">{rule.parts.map((part) => <li key={part}>{part}</li>)}</ul>
      ) : (
        <p className="mb-1 max-w-[80ch]">{rule.parts[0]}</p>
      )}
      <ChangeField
        about={[rule.title, rule.parts[0]].filter(Boolean).join(", ")}
        value={picked.rules[rule.text]}
        remark={remark}
        onChange={(next) => onChange({ rules: put(picked.rules, rule.text, next) })}
      />
    </div>
  );
  return (
    <>
      <Title about={about}>
        {points === 0 ? small : rules === 0 ? check : `${check}, and ${many(rules, "small rule")}`}
      </Title>
      {points + rules > LONG && (
        <div className="mb-4 max-w-md">
          <label className="block font-semibold">
            Find a rule
            <input type="search" value={wanted} placeholder="Such as password" onChange={(event) => setWanted(event.target.value)} className="mt-1 font-normal" />
          </label>
          <p role="status" className="mt-1 text-mute">{word && (found > 0 ? `${many(found, "rule")} with "${wanted.trim()}"` : `No rule has "${wanted.trim()}"`)}</p>
        </div>
      )}
      <div className="max-w-4xl space-y-2.5">
        {themes.map((theme) => (
          <details key={theme.title} open={open || theme.undecided} className="rounded-xl border-2 border-rule bg-sheet">
            <summary className="px-4 py-3">
              <h2 className="inline text-base">{theme.title}</h2>{" "}
              <span className="text-mute">{theme.rules.length}{changed(theme.rules) > 0 && `, ${changed(theme.rules)} to change`}</span>
              <span className="block text-mute">{theme.about}</span>
            </summary>
            {byTitle(theme.rules).map(({ title, rules: some }) =>
              title && theme.rules.length > LONG && !word ? (
                <details key={some[0]!.text} className="border-t border-rule">
                  <summary className="px-4 py-2.5">
                    <h3 className="inline">{title}</h3>{" "}
                    <span className="text-mute">{some.length}{changed(some) > 0 && `, ${changed(some)} to change`}</span>
                  </summary>
                  <div className="pb-1 pl-3">{some.map((rule) => one(rule, theme.undecided))}</div>
                </details>
              ) : (
                <section key={some[0]!.text} className="border-t border-rule py-1">
                  {title && <h3 className="px-4 pt-2">{title}</h3>}
                  {some.map((rule) => one(rule, theme.undecided))}
                </section>
              ),
            )}
          </details>
        ))}
      </div>
    </>
  );
}
