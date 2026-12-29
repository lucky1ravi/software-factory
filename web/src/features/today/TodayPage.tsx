import { useHome } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Loading from "../../components/Loading";
import { usd, when } from "../../format";
import Modules, { NextModule, useNextModules } from "./Modules";
import PastRuns from "./PastRuns";
import Products from "./Products";
import RunRow from "./RunRow";
import StopAll from "./StopAll";

function title(count: number): string {
  if (count === 0) return "Nothing needs you";
  return count === 1 ? "One thing needs you" : `${count} things need you`;
}

export default function TodayPage() {
  const home = useHome();
  const next = useNextModules();
  if (!home.data) return <Loading error={home.error} />;
  const { runs, starting, damaged, me } = home.data;
  const yours = runs.filter((run) => run.needs_you);
  const moving = runs.filter((run) => !run.needs_you && run.status !== "done" && run.status !== "stopped");
  const stopped = runs.filter((run) => !run.needs_you && run.status === "stopped");
  const done = runs.filter((run) => run.status === "done");
  const action = (waiting: string | null) => (waiting === "answer" ? "Answer" : "Review");
  return (
    <>
      <Band title={title(yours.length)} note="What is marked in colour needs you. Everything else runs by itself.">
        <p className="mt-2 text-mute">
          <b className="text-ink">{moving.length + starting.length}</b> under way
          <span className="ml-6">
            <b className="text-ink">{usd(home.data.today_usd)}</b> of {usd(home.data.day_usd)} used today
          </span>
        </p>
      </Band>
      <Body>
        {home.error && <p role="status" className="text-warn">Not fresh: {home.error.message}</p>}
        {me.approver && home.data.stopped_by && <StopAll stoppedBy={home.data.stopped_by} why={home.data.stopped_why} />}
        <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_minmax(0,28rem)]">
        <div className="min-w-0 space-y-5">
        <section aria-labelledby="yours" className="space-y-3">
          <h2 id="yours">Waiting for you</h2>
          {yours.length === 0 && next.length === 0 && <p className="text-mute">Nothing. You can close the app.</p>}
          <ul className="space-y-3">
            {yours.map((run) => <RunRow key={run.id} run={run} action={action(run.waiting)} />)}
          </ul>
          {next.map((one) => <NextModule key={one.product.app} {...one} />)}
        </section>
        <section aria-labelledby="moving" className="space-y-3">
          <h2 id="moving">Under way</h2>
          {moving.length === 0 && starting.length === 0 && (
            <p className="text-mute">
              No work is under way. <a href="#/new" className="font-semibold underline">Start a request</a>
            </p>
          )}
          <ul className="space-y-3">
            {moving.map((run) => <RunRow key={run.id} run={run} action="Open" />)}
            {starting.map((item) => (
              <li key={item.issue} className="rounded-xl border border-rule bg-sheet p-4 sm:px-5">
                <h3 className="text-lg leading-snug">{item.title}</h3>
                <p className="text-mute">Sent {when(item.since)}. The factory is starting it.</p>
              </li>
            ))}
          </ul>
        </section>
        <Modules />
        </div>
        <div className="min-w-0 space-y-5">
        <Products runs={runs} />
        {stopped.length > 0 && <PastRuns title="Stopped" runs={stopped} />}
        {done.length > 0 && <PastRuns title="Finished" runs={done} />}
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
