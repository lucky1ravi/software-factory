import { useApps, useHome, useProducts, useTickets } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Figures from "../../components/Figures";
import Loading from "../../components/Loading";
import { usd, when } from "../../format";
import { runLink } from "../../router";
import { NextModule, useNextModules } from "./Modules";
import { allProducts } from "./products";
import RunRow from "./RunRow";
import StopAll from "./StopAll";

/** The first screen shows this many of a list. The rest is on the Requests page. */
const FIRST = 10;

function title(count: number): string {
  if (count === 0) return "Nothing needs you";
  return count === 1 ? "One thing needs you" : `${count} things need you`;
}

export default function TodayPage() {
  const home = useHome();
  const apps = useApps();
  const used = useProducts();
  const tickets = useTickets();
  const next = useNextModules();
  if (!home.data) return <Loading error={home.error} />;
  const { runs, starting, damaged, me, counts } = home.data;
  const yours = runs.filter((run) => run.needs_you);
  const moving = runs.filter((run) => !run.needs_you && run.status !== "done" && run.status !== "stopped");
  const done = runs
    .filter((run) => run.status === "done")
    .sort((a, b) => (b.finished_at ?? "").localeCompare(a.finished_at ?? ""));
  const products = allProducts(used.data ?? [], tickets.data ?? [], apps.data ?? []);
  const action = (waiting: string | null) => (waiting === "answer" ? "Answer" : "Review");
  const all = (count: number) => (
    <p>
      <a href="#/requests" className="font-semibold underline underline-offset-4">See all {count} in Requests</a>
    </p>
  );
  return (
    <>
      <Band title={title(yours.length)} note="What is marked in colour needs you. Everything else runs by itself." />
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
        <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_minmax(0,26rem)]">
          <div className="min-w-0 space-y-5">
            <section aria-labelledby="yours" className="space-y-3">
              <h2 id="yours">Waiting for you</h2>
              {yours.length === 0 && next.length === 0 && <p className="text-mute">Nothing. You can close the app.</p>}
              <ul className="space-y-3">
                {yours.slice(0, FIRST).map((run) => <RunRow key={run.id} run={run} action={action(run.waiting)} />)}
              </ul>
              {yours.length > FIRST && all(yours.length)}
              {next.slice(0, FIRST).map((one) => <NextModule key={one.product.app} {...one} />)}
            </section>
            <section aria-labelledby="moving" className="space-y-3">
              <h2 id="moving">Under way</h2>
              {moving.length === 0 && starting.length === 0 && (
                <p className="text-mute">
                  No work is under way. <a href="#/new" className="font-semibold underline">Start a request</a>
                </p>
              )}
              <ul className="space-y-3">
                {moving.slice(0, FIRST).map((run) => <RunRow key={run.id} run={run} action="Open" />)}
                {starting.map((item) => (
                  <li key={item.issue} className="rounded-xl border border-rule bg-sheet p-4 sm:px-5">
                    <h3 className="text-lg leading-snug">{item.title}</h3>
                    <p className="text-mute">Sent {when(item.since)}. The factory is starting it.</p>
                  </li>
                ))}
              </ul>
              {moving.length > FIRST && all(moving.length)}
            </section>
          </div>
          <div className="min-w-0 space-y-5">
            <Card title="Finished last">
              {done.length === 0 && <p className="text-mute">Nothing yet.</p>}
              <ul>
                {done.slice(0, 8).map((run) => (
                  <li key={run.id} className="border-t border-rule py-2 first:border-t-0">
                    <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a>
                    <span className="block text-sm text-mute">
                      {run.app}
                      {run.finished_at ? `, ${when(run.finished_at)}` : ""}, {usd(run.spent_usd)}
                    </span>
                  </li>
                ))}
              </ul>
              {counts.done > 8 && all(counts.done)}
            </Card>
          </div>
        </div>
        {Object.entries(damaged).map(([id, reason]) => (
          <p key={id} role="alert" className="text-warn">The record of run {id} can't be read: {reason}</p>
        ))}
        {me.approver && !home.data.stopped_by && <StopAll stoppedBy={null} why={null} />}
        <p className="text-mute">
          Signed in as {me.login}
          {me.approver ? "." : ", who can ask but not approve."}
        </p>
      </Body>
    </>
  );
}
