import { useState } from "react";

import { useRuns } from "../../api/queries";
import Card from "../../components/Card";
import { usd, when } from "../../format";
import { runLink } from "../../router";
import { kindOf, stateOfRun } from "../requests/runs";

const PAGE = 25;

/** A product's requests in the order they were sent, numbered from the first one. */
export default function Development({ product }: { product: string }) {
  const [oldestFirst, setOldestFirst] = useState(true);
  const [page, setPage] = useState(0);
  const runs = useRuns({ product, sort: "started", down: !oldestFirst, page, size: PAGE });
  const button = "min-h-9 rounded-md border border-rule px-3 text-sm font-semibold disabled:opacity-40";
  if (!runs.data) return <Card><p className="text-mute">{runs.error ? runs.error.message : "Reading…"}</p></Card>;
  const { rows, total, page: at } = runs.data;
  if (!total) return <Card><p className="text-mute">Nothing has been developed for this product yet.</p></Card>;
  const pages = Math.ceil(total / PAGE);
  // The number of a request counts from the product's first one, whichever way it is shown.
  const list = rows.map((run, index) => ({ run, step: oldestFirst ? at * PAGE + index + 1 : total - at * PAGE - index }));
  return (
    <Card title="Development, step by step">
      <button type="button" className={button} onClick={() => { setOldestFirst(!oldestFirst); setPage(0); }}>
        {oldestFirst ? "Show newest first" : "Show oldest first"}
      </button>
      <ol className="mt-4">
        {list.map(({ run, step }) => {
          const state = stateOfRun(run);
          return (
            <li key={run.id} className="group relative flex gap-4 pb-5 last:pb-0">
              <span aria-hidden="true" className="absolute top-8 bottom-0 left-[15px] w-0.5 bg-rule group-last:hidden" />
              <span className={`z-10 grid size-8 shrink-0 place-items-center rounded-full text-sm font-semibold ${state === "needs_you" ? "bg-attn text-attnink" : state === "done" ? "bg-primary text-primaryink" : "bg-soft"}`}>
                {step}
              </span>
              <div className="min-w-0 flex-1">
                <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a>
                <p className="text-sm text-mute">
                  {kindOf(run)}. Sent {when(run.started_at)}
                  {run.finished_at ? `, finished ${when(run.finished_at)}` : ""}. {usd(run.spent_usd)}.
                </p>
                <p className="text-sm">{run.headline}</p>
              </div>
            </li>
          );
        })}
      </ol>
      {pages > 1 && (
        <div className="mt-4 flex items-center gap-3 text-sm">
          <button type="button" className={button} disabled={at === 0} onClick={() => setPage(at - 1)}>Previous</button>
          <span>Page {at + 1} of {pages}</span>
          <button type="button" className={button} disabled={at >= pages - 1} onClick={() => setPage(at + 1)}>Next</button>
        </div>
      )}
    </Card>
  );
}
