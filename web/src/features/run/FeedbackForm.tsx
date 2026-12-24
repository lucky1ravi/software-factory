import { useState } from "react";

import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import Button from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";

interface Props {
  id: string;
  agents: { agent: string; label: string }[];
}

export default function FeedbackForm({ id, agents }: Props) {
  const [agent, setAgent] = useState(agents[0]?.agent ?? "");
  const [text, setText] = useState("");
  const send = useSend((good: boolean) =>
    post(`/api/runs/${encodeURIComponent(id)}/feedback`, { good, agent, text }),
  );
  const give = (good: boolean) => send.mutate(good, { onSuccess: () => setText("") });
  const blocked = send.isPending || !text.trim();
  return (
    <details className="rounded-xl border border-rule bg-sheet p-4 sm:p-5">
      <summary className="font-semibold">Teach the agents</summary>
      <p className="my-3 text-mute">This changes nothing in this run. It becomes a lesson that you can approve.</p>
      <div className="space-y-3">
        <label className="block font-semibold">
          Which agent?
          <select value={agent} onChange={(e) => setAgent(e.target.value)} className="mt-1 font-normal">
            {agents.map((one) => <option key={one.agent} value={one.agent}>{one.label}</option>)}
          </select>
        </label>
        <label className="block font-semibold">
          What was good or wrong?
          <textarea rows={3} maxLength={600} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
        </label>
        <div className="flex flex-wrap gap-3">
          <Button look="plain" disabled={blocked} onClick={() => give(true)}>Good, keep doing this</Button>
          <Button look="plain" disabled={blocked} onClick={() => give(false)}>Wrong, don't repeat this</Button>
        </div>
        <ErrorNote error={send.error} />
        {send.isSuccess && <p role="status">Sent. It shows up under <a href="#/lessons" className="underline">Lessons</a> in a minute.</p>}
      </div>
    </details>
  );
}
