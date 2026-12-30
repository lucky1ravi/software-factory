import { useState } from "react";

import { useRuns } from "../../api/queries";
import Button from "../../components/Button";
import Card from "../../components/Card";
import { usd, when } from "../../format";
import { runLink } from "../../router";
import { doing, kindOf, StateMark, stateOfRun } from "../requests/runs";

const PAGE = 25;

/** A product's requests in the order they were sent, numbered from the first one. */
export default function Development({ product }: { product: string }) {
  const [oldestFirst, setOldestFirst] = useState(true);
  const [page, setPage] = useState(0);
  const runs = useRuns({ product, sort: "started", down: !oldestFirst, page, size: PAGE });
  if (!runs.data) return <Card><p className="text-mute">{runs.error ? runs.error.message : "Reading…"}</p></Card>;
  const { rows, total, page: at } = runs.data;
  if (!total) return <Card><p className="text-mute">Nothing has been developed for this product yet.</p></Card>;
  const pages = Math.ceil(total / PAGE);
  // The number of a request counts from the product's first one, whichever way it is shown.
  const list = rows.map((run, index) => ({ run, step: oldestFirst ? at * PAGE + index + 1 : total - at * PAGE - index }));
  return (
    <Card
      title="Development, step by step"
      tools={
        <Button look="plain" onClick={() => { setOldestFirst(!oldestFirst); setPage(0); }}>
          {oldestFirst ? "Show newest first" : "Show oldest first"}
        </Button>
      }
    >
      <ol>
        {list.map(({ run, step }) => {
          const state = stateOfRun(run);
          return (
            <li key={run.id} className="group relative flex gap-4 pb-5 last:pb-0">
              <span aria-hidden="true" className="absolute top-8 bottom-0 left-[15px] w-0.5 bg-rule group-last:hidden" />
              <span className={`z-10 grid size-8 shrink-0 place-items-center rounded-full text-sm font-semibold ${state === "needs_you" ? "bg-attn text-attnink" : state === "done" ? "bg-oksoft text-ok" : "bg-soft"}`}>
                {step}
              </span>
              <div className="min-w-0 flex-1">
                <p className="flex flex-wrap items-center gap-x-2.5 gap-y-1"><a href={runLink(run.id)} className="name">{run.title}</a><StateMark run={run} /></p>
                <p className="text-sm text-mute">
                  {kindOf(run)}. Sent {when(run.started_at)}
                  {run.finished_at ? `, finished ${when(run.finished_at)}` : ""}. {usd(run.spent_usd)}.
                </p>
                {doing(run) && <p className="text-sm">{doing(run)}</p>}
              </div>
            </li>
          );
        })}
      </ol>
      {pages > 1 && (
        <div className="mt-4 flex items-center gap-3 text-sm">
          <Button look="plain" disabled={at === 0} onClick={() => setPage(at - 1)}>Previous</Button>
          <span className="tabular-nums">Page {at + 1} of {pages}</span>
          <Button look="plain" disabled={at >= pages - 1} onClick={() => setPage(at + 1)}>Next</Button>
        </div>
      )}
    </Card>
  );
}
