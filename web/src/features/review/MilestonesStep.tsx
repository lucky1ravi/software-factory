import { useState } from "react";

import type { Review } from "../../api/types";
import Button from "../../components/Button";
import { many } from "../../format";
import Title from "../flow/Title";
import ChangeField from "./ChangeField";
import { milestonesOf, type Picked } from "./picked";

interface Props {
  review: Review;
  picked: Picked;
  onChange: (part: Partial<Picked>) => void;
}

/** "M1", or "M1 and M2". */
const together = (names: string[]) => names.join(", ").replace(/, ([^,]*)$/, " and $1");

/** The pieces that a large product is built in: first in one sentence, then one at a time. */
export default function MilestonesStep({ review, picked, onChange }: Props) {
  const all = milestonesOf(review);
  const [at, setAt] = useState(0);
  const one = all[Math.min(at, all.length - 1)]!;
  const first = all[0]!;
  const lists: [string, string[]][] = [
    ["When it is finished, you can try this", one.done_when],
    ["It has", one.has],
    ["Not yet", one.not_yet],
    ["You must give this before it can be built", one.needs_from_you ?? []],
  ];
  // Milestones that need only earlier ones can be built at the same time.
  const beside = all.filter((other) => other !== one && (one.wave ?? 0) > 0 && other.wave === one.wave).map((other) => other.id);
  return (
    <>
      <Title about={`The prototype shows the whole product. It is too much to build in one go, so it is built in ${many(all.length, "milestone")}. Each one is a part that people can use, and it is released when it is finished. The first is "${first.name}".`}>
        Is this the right order to build it in?
      </Title>
      <div className="one-by-one space-y-6">
        <section aria-labelledby="milestone" className="rounded-xl border border-rule bg-sheet">
          <header className="flex flex-wrap items-center justify-between gap-3 border-b border-rule px-4 py-3">
            <div className="min-w-0">
              <p className="text-sm text-mute" aria-live="polite">Milestone {at + 1} of {all.length}</p>
              <h2 id="milestone" className="text-lg leading-snug">{one.name}</h2>
            </div>
            <div className="flex gap-2">
              <Button look="plain" disabled={at === 0} onClick={() => setAt(at - 1)}>Previous milestone</Button>
              <Button look="plain" disabled={at === all.length - 1} onClick={() => setAt(at + 1)}>Next milestone</Button>
            </div>
          </header>
          <div className="space-y-4 px-4 py-4">
            {lists.map(([title, lines]) => lines.length > 0 && (
              <div key={title}>
                <h3 className="text-sm font-semibold text-mute">{title}</h3>
                <ul className="mt-1 list-disc space-y-1 pl-5 text-base">{lines.map((line) => <li key={line}>{line}</li>)}</ul>
              </div>
            ))}
            <p className="text-sm text-mute">
              {one.needs.length > 0 ? `It builds on ${together(one.needs)}.` : "It builds on nothing before it."}
              {one.requirements > 0 && ` It covers ${many(one.requirements, "requirement")}.`}
              {beside.length > 0 && ` It can be built at the same time as ${together(beside)}.`}
            </p>
          </div>
        </section>
        <ChangeField about="the milestones" remark value={picked.cut} onChange={(cut) => onChange({ cut })}>
          <p className="text-base">After your approval, the design of what all milestones share is made, and you approve it. Then this request ends, and you start each milestone from the list on the Today page. A milestone can be started once the ones that it builds on are finished. If something should come earlier or later, or belongs together, say it here. Only the cut is made again.</p>
        </ChangeField>
      </div>
    </>
  );
}
