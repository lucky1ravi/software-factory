import type { ReactNode } from "react";

import { useApps, useHome, useHomeRuns, useProducts, useTickets } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Figures from "../../components/Figures";
import Icon from "../../components/Icon";
import Loading from "../../components/Loading";
import { usd, when } from "../../format";
import { runLink } from "../../router";
import Modules, { NextModule, useNextModules } from "./Modules";
import { allProducts } from "./products";
import RunRow from "./RunRow";
import StopAll from "./StopAll";

/** The first screen shows this many of a list. The rest is on the Requests page. */
const FIRST = 10;

function title(count: number): string {
  if (count === 0) return "Nothing needs you";
  return count === 1 ? "One thing needs you" : `${count} things need you`;
}

const ACTIONS: Record<string, string> = { answer: "Answer", gate: "Review" };

function All({ count }: { count: number }) {
  return <p className="border-t border-rule px-4 py-3 sm:px-5"><a href="#/requests" className="link">See all {count} in Requests</a></p>;
}

/** A list of requests under its name, in one frame. */
function Runs({ id, title: name, count, children }: { id: string; title: string; count: number; children: ReactNode }) {
  return (
    <section aria-labelledby={id} className="overflow-hidden rounded-xl border border-rule bg-sheet shadow-card">
      <h2 id={id} className="flex items-center gap-2 border-b border-rule px-4 py-3 sm:px-5">
        {name}
        {count > 0 && <span className="font-normal text-mute tabular-nums">{count}</span>}
      </h2>
      {children}
    </section>
  );
}

export default function TodayPage() {
  const home = useHome();
  const runs = useHomeRuns();
  const apps = useApps();
  const used = useProducts();
  const tickets = useTickets();
  const next = useNextModules();
  if (!home.data) return <Loading error={home.error} />;
  const { starting, damaged, me, counts } = home.data;
  const yours = runs.filter((run) => run.needs_you);
  const moving = runs.filter((run) => !run.needs_you && run.status !== "done" && run.status !== "stopped");
  const done = runs
    .filter((run) => run.status === "done")
    .sort((a, b) => (b.finished_at ?? "").localeCompare(a.finished_at ?? ""));
  const products = allProducts(used.data ?? [], tickets.data ?? [], apps.data ?? []);
  const list = "one-by-one divide-y divide-rule";
  const empty = "px-4 py-5 text-mute sm:px-5";
  return (
    <>
      <Band title={title(yours.length)} note={yours.length > 0 ? "Everything else runs by itself." : "Everything runs by itself. You can close the app."} />
      <Body>
        {home.error && <p role="status" className="text-warn">Not fresh: {home.error.message}</p>}
        {me.approver && home.data.stopped_by && <StopAll stoppedBy={home.data.stopped_by} why={home.data.stopped_why} />}
        <Figures
          figures={[
            { label: "Needs you", value: yours.length, attention: yours.length > 0 },
            { label: "Under way", value: moving.length + starting.length, href: "#/requests" },
            { label: "Finished", value: counts.done, href: "#/requests" },
            { label: "Products", value: products.length, href: "#/products" },
            { label: "Open faults", value: tickets.data ? tickets.data.length : "Not read", href: "#/alerts" },
            { label: `Used today, of ${usd(home.data.day_usd)}`, value: usd(home.data.today_usd), href: "#/money" },
          ]}
        />
        <div className="grid items-start gap-5 @6xl/main:grid-cols-[minmax(0,1fr)_minmax(0,22rem)]">
          <div className="min-w-0 space-y-5">
            {yours.length > 0 && (
              <Runs id="yours" title="Waiting for you" count={yours.length}>
                <ul className={list}>
                  {yours.slice(0, FIRST).map((run) => <RunRow key={run.id} run={run} action={ACTIONS[run.waiting ?? ""] ?? "Decide"} />)}
                </ul>
                {yours.length > FIRST && <All count={yours.length} />}
              </Runs>
            )}
            {next.slice(0, FIRST).map((one) => <NextModule key={one.product.app} {...one} />)}
            {/* A new product has no page of its own before its first milestone is built. */}
            <Modules onlyNew />
            <Runs id="moving" title="Under way" count={moving.length + starting.length}>
              {moving.length === 0 && starting.length === 0 && (
                <p className={empty}>No work is under way. <a href="#/new" className="link">Start a request</a></p>
              )}
              <ul className={list}>
                {moving.slice(0, FIRST).map((run) => <RunRow key={run.id} run={run} action="Open" />)}
                {starting.map((item) => (
                  <li key={item.issue} className="px-4 py-4 sm:px-5">
                    <h3 className="text-base leading-snug">{item.title}</h3>
                    <p className="text-mute">Sent {when(item.since)}. The factory is starting it.</p>
                  </li>
                ))}
              </ul>
              {moving.length > FIRST && <All count={moving.length} />}
            </Runs>
          </div>
          <Runs id="done" title="Finished last" count={0}>
            {done.length === 0 && <p className={empty}>Nothing yet.</p>}
            <ul className="divide-y divide-rule">
              {done.slice(0, 8).map((run) => (
                <li key={run.id}>
                  <a href={runLink(run.id)} className="group flex items-center gap-3 px-4 py-2.5 -outline-offset-2 transition-colors hover:bg-soft/60 sm:px-5">
                    <span className="min-w-0 flex-1">
                      <span className="block font-medium group-hover:text-primary">{run.title}</span>
                      <span className="block text-sm text-mute">
                        {[run.app, run.finished_at && when(run.finished_at), usd(run.spent_usd)].filter(Boolean).join(", ")}
                      </span>
                    </span>
                    <Icon name="right" size={16} className="text-mute" />
                  </a>
                </li>
              ))}
            </ul>
            {counts.done > 8 && <All count={counts.done} />}
          </Runs>
        </div>
        {Object.entries(damaged).map(([id, reason]) => (
          <p key={id} role="alert" className="text-warn">The record of run {id} can't be read: {reason}</p>
        ))}
        {me.approver && !home.data.stopped_by && <StopAll stoppedBy={null} why={null} />}
      </Body>
    </>
  );
}
