import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import type { KnownMistake } from "../../api/types";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";

const readers = (one: KnownMistake) =>
  one.every_agent ? "Every agent" : one.agents.map((agent) => agent.title).join(", ");

function Item({ one }: { one: KnownMistake }) {
  const send = useSend((on: boolean) => post(`/api/known-mistakes/${encodeURIComponent(one.id)}`, { on }));
  return (
    <li className="border-t border-rule py-3 first:border-t-0 first:pt-0 last:pb-0">
      <p>
        <strong className="font-semibold">{one.id}</strong> {one.rule}
      </p>
      <p className="text-sm text-mute">
        {readers(one)}. Seen in:{" "}
        {one.url ? (
          <a href={one.url} target="_blank" rel="noreferrer" className="link">
            {one.source}
          </a>
        ) : (
          one.source
        )}
      </p>
      <div className="mt-2 flex flex-wrap items-center gap-3">
        {!one.on && <strong>Off: agents don't read this one.</strong>}
        <Button look="plain" disabled={send.isPending || send.isSuccess} onClick={() => send.mutate(!one.on)}>
          {one.on ? "Turn off" : "Turn on"} {one.id}
        </Button>
        {send.isSuccess && <span role="status">Sent. It takes effect in about a minute.</span>}
      </div>
      {send.error && <ErrorNote error={send.error} />}
    </li>
  );
}

export default function KnownMistakes({ mistakes }: { mistakes: KnownMistake[] }) {
  if (mistakes.length === 0) return null;
  const off = mistakes.filter((one) => !one.on).length;
  return (
    <details>
      <summary className="py-2 font-semibold">
        Known from the start ({mistakes.length}
        {off > 0 && `, ${off} off`})
      </summary>
      <Card>
        <p>
          Mistakes that others made, or that testing the factory found. Agents read these from
          the first day. An approver can turn one off. The words change by pull request.
        </p>
        <ul className="mt-4">
          {mistakes.map((one) => (
            <Item key={`${one.id} ${one.on}`} one={one} />
          ))}
        </ul>
      </Card>
    </details>
  );
}
