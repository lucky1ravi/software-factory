import { useHome } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import { usd, when } from "../../format";
import { runLink } from "../../router";
import RunRow from "./RunRow";
import StopAll from "./StopAll";
import TrackBoard from "./TrackBoard";

function title(count: number): string {
  if (count === 0) return "Nothing needs you";
  return count === 1 ? "One thing needs you" : `${count} things need you`;
}

export default function TodayPage() {
  const home = useHome();
  if (!home.data) return <Loading error={home.error} />;
  const { runs, starting, damaged, me } = home.data;
  const yours = runs.filter((run) => run.needs_you);
  const moving = runs.filter((run) => !run.needs_you && run.status !== "done");
  const done = runs.filter((run) => run.status === "done");
  const open = [...yours, ...moving];
  return (
    <>
      <Band title={title(yours.length)} note="Pink is where you come in. Everything else runs by itself.">
        <TrackBoard runs={open} />
      </Band>
      <Body>
        {home.error && <p role="status" className="text-warn">Not fresh: {home.error.message}</p>}
        {me.approver && <StopAll stoppedBy={home.data.stopped_by} why={home.data.stopped_why} />}
        <Card title="Waiting for you">
          {yours.length === 0 && <p className="text-mute">Nothing. You can close the app.</p>}
          {yours.map((run) => (
            <RunRow key={run.id} run={run} action={run.waiting === "answer" ? "Answer" : "Review"} />
          ))}
        </Card>
        <Card title="Under way">
          {moving.length === 0 && starting.length === 0 && (
            <p className="text-mute">
              No work is under way. <a href="#/new" className="font-semibold underline">Start a request</a>
            </p>
          )}
          {moving.map((run) => (
            <RunRow key={run.id} run={run} action="Open" />
          ))}
          {starting.map((item) => (
            <p key={item.issue} className="border-t border-rule py-3 first:border-t-0">
              <span className="font-semibold">{item.title}</span>
              <span className="block text-mute">Sent {when(item.since)}. The factory is starting it.</span>
            </p>
          ))}
        </Card>
        {done.length > 0 && (
          <Card title="Finished">
            <ul>
              {done.map((run) => (
                <li key={run.id} className="flex justify-between gap-4 border-t border-rule py-2 first:border-t-0">
                  <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a>
                  <span className="shrink-0 text-mute">{usd(run.spent_usd)}</span>
                </li>
              ))}
            </ul>
          </Card>
        )}
        {Object.entries(damaged).map(([id, reason]) => (
          <p key={id} role="alert" className="text-warn">The record of run {id} can't be read: {reason}</p>
        ))}
        <p className="text-mute">
          {usd(home.data.today_usd)} of {usd(home.data.day_usd)} used today. Signed in as {me.login}
          {me.approver ? "." : ", who can ask but not approve."}
        </p>
      </Body>
    </>
  );
}
