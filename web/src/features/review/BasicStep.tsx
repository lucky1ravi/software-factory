import type { Review } from "../../api/types";
import Choices from "../flow/Choices";
import Title from "../flow/Title";
import { answersOf, asksOf, OWN, standOf, type Picked } from "./picked";

interface Props {
  review: Review;
  at: number;
  picked: Picked;
  onChange: (part: Partial<Picked>) => void;
  onChoose: (choice: number) => void;
}

/** Why a person is asked, in one sentence before the question. */
const LEADS = {
  assumed: "Nobody said this, so the agents went with a guess.",
  doubted: "The reviewer isn't sure that this is right.",
  open: "Nobody dealt with this yet.",
};

/** One standard feature that needs a word from a person: what it is, how it stands, and what they can say. */
export default function BasicStep({ review, at, picked, onChange, onChoose }: Props) {
  const ask = asksOf(review)[at]!;
  const pick = picked.basics[at];
  const title = ask.title || ask.name;
  const guessed = ask.why === "assumed";
  // What is said about the product itself belongs to no area.
  const lead = `${LEADS[ask.why]}${ask.area ? "" : " Which standard features the product needs depends on it."}`;
  // Under the reviewer's sentence the feature is named in full. Under its own name, only what the name leaves out.
  const feature: [string, string | false] = ask.title
    ? ["Standard feature", ask.expected || ask.name]
    : [ask.name.endsWith("?") ? "The question in full" : "What is expected", ask.expected !== ask.name && ask.expected];
  const rows = [feature, [guessed ? "The guess" : "How it is now", standOf(ask)], ["What the reviewer says", ask.more]].filter(
    (row): row is [string, string] => Boolean(row[1]),
  );
  return (
    <>
      <Title lead={lead}>{title}</Title>
      <dl className="mb-5 grid gap-x-5 rounded-xl bg-soft px-4 py-3 text-base sm:grid-cols-[max-content_minmax(0,1fr)] sm:gap-y-1.5">
        {rows.map(([label, words]) => (
          <div key={label} className="contents">
            <dt className="text-sm leading-6 font-semibold text-mute">{label}</dt>
            <dd className="max-sm:mb-2 first-letter:uppercase">{words}</dd>
          </div>
        ))}
      </dl>
      <Choices
        legend={title}
        options={answersOf(ask).map((one, place) => ({ ...one, chosen: pick === place }))}
        onChoose={onChoose}
        own={{
          chosen: pick === OWN,
          value: picked.basicsOwn[at] ?? "",
          name: guessed ? "Change it" : undefined,
          means: guessed ? "Say what it should be" : undefined,
          label: "What should it be?",
          hint: "What should it be?",
          onChange: (text) => onChange({ basicsOwn: { ...picked.basicsOwn, [at]: text } }),
        }}
      />
    </>
  );
}
