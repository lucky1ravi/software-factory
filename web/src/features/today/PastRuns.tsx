import { useState } from "react";

import type { Summary } from "../../api/types";
import Button from "../../components/Button";
import Card from "../../components/Card";
import { usd } from "../../format";
import { runLink } from "../../router";

/** How many show before "Show all". */
const FIRST = 10;

interface Props {
  title: string;
  runs: Summary[];
}

/** Runs that have ended. The list only grows, so it can be searched. */
export default function PastRuns({ title, runs }: Props) {
  const [wanted, setWanted] = useState("");
  const [all, setAll] = useState(false);
  const words = wanted.trim().toLowerCase();
  const found = runs.filter((run) => `${run.title} ${run.app} ${run.issue}`.toLowerCase().includes(words));
  const shown = all || words ? found : found.slice(0, FIRST);
  return (
    <Card title={title}>
      {runs.length > FIRST && (
        <label className="mb-2 block max-w-sm font-semibold">
          Find in {title.toLowerCase()}
          <input type="search" value={wanted} onChange={(e) => setWanted(e.target.value)} className="mt-1 font-normal" />
        </label>
      )}
      <ul>
        {shown.map((run) => (
          <li key={run.id} className="flex justify-between gap-4 border-t border-rule py-2 first:border-t-0">
            <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a>
            <span className="shrink-0 text-mute">{usd(run.spent_usd)}</span>
          </li>
        ))}
      </ul>
      {words && found.length === 0 && <p className="text-mute">No run matches.</p>}
      {shown.length < found.length && (
        <Button look="plain" onClick={() => setAll(true)} className="mt-2">Show all {found.length}</Button>
      )}
    </Card>
  );
}
