import { useState } from "react";

import { post } from "../../api/client";
import { useApps, useSend } from "../../api/queries";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";

export default function SignalsForm() {
  const apps = useApps();
  const [app, setApp] = useState("");
  const [signals, setSignals] = useState("");
  const send = useSend((input: { app: string; signals: string }) => post("/api/alerts", input));
  return (
    <Card title="Got an alert or a complaint?">
      <form
        className="max-w-2xl space-y-3"
        onSubmit={(event) => {
          event.preventDefault();
          send.mutate({ app, signals }, { onSuccess: () => setSignals("") });
        }}
      >
        <label className="block font-semibold">
          Which app?
          <select required value={app} onChange={(e) => setApp(e.target.value)} className="mt-1 font-normal">
            <option value="">Choose an app</option>
            {apps.data?.map((a) => <option key={a.name}>{a.name}</option>)}
          </select>
        </label>
        <label className="block font-semibold">
          Paste the messages
          <textarea required rows={6} value={signals} onChange={(e) => setSignals(e.target.value)} className="mt-1 font-normal" />
        </label>
        <p className="text-mute">Take out passwords and personal details first. What you paste is stored on GitHub.</p>
        {send.isSuccess && <p role="status" className="font-semibold">Sent. A ticket shows here if it is a real problem.</p>}
        <ErrorNote error={send.error} />
        <Button type="submit" disabled={send.isPending}>Ask the factory to look</Button>
      </form>
    </Card>
  );
}
