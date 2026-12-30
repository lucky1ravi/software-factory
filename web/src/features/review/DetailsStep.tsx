import { useState, type SyntheticEvent } from "react";

import type { Review, Rule } from "../../api/types";
import { many } from "../../format";
import Title from "../flow/Title";
import ChangeField, { put } from "./ChangeField";
import { rulesOf, type Picked } from "./picked";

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
  // What a person opened or closed. It is the same again after a search.
  const [opened, setOpened] = useState<Record<string, boolean>>({});
  const { points, rules } = rulesOf(review);
  const small = `${many(rules, "small rule")}, already filled in`;
  const check = many(points, "point to check", "points to check");
  let about = "Nobody told the agents these, so they chose. You can go on, or open what you care about.";
  if (points > 0) about = `Read ${points === 1 ? "this" : "these"} before you decide.`;
  if (points > 0 && rules > 0) about = "Read the points first. The agents chose the small rules, so open only what you care about.";
  const word = wanted.trim().toLowerCase();
  const finds = (rule: Rule) => rule.text.toLowerCase().includes(word);
  const themes = review.themes
    .map((theme) => ({
      ...theme,
      rules: theme.rules.filter(finds),
      groups: byTitle(theme.rules)
        .map(({ title, rules: all }) => ({ title, name: all[0]!.text, some: all.filter(finds) }))
        .filter(({ some }) => some.length > 0),
      // In a long theme each requirement opens by itself.
      long: theme.rules.length > LONG,
      // A single theme has nothing beside it, so there is no reason to close it.
      start: theme.undecided || review.themes.length === 1,
    }))
    .filter((theme) => theme.rules.length > 0);
  const found = themes.reduce((sum, theme) => sum + theme.rules.length, 0);
  const fold = (name: string, start: boolean) => ({
    open: word !== "" || (opened[name] ?? start),
    onToggle: ({ currentTarget: { open } }: SyntheticEvent<HTMLDetailsElement>) => {
      if (!word) setOpened((all) => ({ ...all, [name]: open }));
    },
  });
  const changed = (some: Rule[]) => some.filter((rule) => picked.rules[rule.text]?.trim()).length;
  const share = (some: Rule[]) => (
    <span className="ml-2 font-normal text-mute">{some.length}{changed(some) > 0 && `, ${changed(some)} to change`}</span>
  );
  const one = (rule: Rule, remark: boolean) => (
    <div key={rule.text} className={`rounded-lg px-3 py-2 transition-colors ${picked.rules[rule.text] === undefined ? "" : "bg-chosen"}`}>
      <ChangeField
        about={[rule.title, rule.parts[0]].filter(Boolean).join(", ")}
        value={picked.rules[rule.text]}
        remark={remark}
        onChange={(next) => onChange({ rules: put(picked.rules, rule.text, next) })}
      >
        {rule.parts.length > 1 ? (
          <ul className="max-w-[80ch] list-disc pl-5 marker:text-mute">{rule.parts.map((part) => <li key={part}>{part}</li>)}</ul>
        ) : (
          <p className="max-w-[80ch]">{rule.parts[0]}</p>
        )}
      </ChangeField>
    </div>
  );
  return (
    <>
      <Title about={about}>
        {points === 0 ? small : rules === 0 ? check : `${check}, and ${many(rules, "small rule")}`}
      </Title>
      <div className="max-w-4xl">
        {points + rules > LONG && (
          <div className="mb-3 max-w-md">
            <input type="search" aria-label="Find a rule" value={wanted} placeholder="Find a rule, such as password" onChange={(event) => setWanted(event.target.value)} />
            <p role="status" className="mt-1 min-h-6 text-sm text-mute">{word && (found > 0 ? `${many(found, "rule")} with "${wanted.trim()}"` : `No rule has "${wanted.trim()}"`)}</p>
          </div>
        )}
        <div className="one-by-one space-y-2.5">
          {themes.map((theme) => (
            <details key={theme.title} {...fold(theme.title, theme.start)} className="rounded-xl border border-rule bg-sheet">
              <summary className="flex items-baseline px-4 py-3 hover:text-primary">
                <span className="min-w-0 flex-1">
                  <h2 className="inline text-base">{theme.title}</h2>
                  {share(theme.rules)}
                  <span className="block font-normal text-mute">{theme.about}</span>
                </span>
              </summary>
              <div className="border-t border-rule px-1 pb-2 sm:px-3">
                {theme.groups.map(({ title, name, some }) =>
                  title && theme.long ? (
                    <details key={name} {...fold(name, false)} className="border-b border-rule last:border-b-0">
                      <summary className="px-3 py-2.5 hover:text-primary">
                        <h3 className="inline">{title}</h3>
                        {share(some)}
                      </summary>
                      <div className="pb-2 sm:pl-4">{some.map((rule) => one(rule, theme.undecided))}</div>
                    </details>
                  ) : (
                    <section key={name} className="border-b border-rule py-1.5 last:border-b-0">
                      {title && <h3 className="px-3 pt-1.5">{title}</h3>}
                      {some.map((rule) => one(rule, theme.undecided))}
                    </section>
                  ),
                )}
              </div>
            </details>
          ))}
        </div>
      </div>
    </>
  );
}
