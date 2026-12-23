import { useState, type FormEvent } from "react";

import { post } from "../../api/client";
import { useApps, useSend } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";

const EMPTY = { title: "", want: "", app: "", when: "" };

export default function NewRequestPage() {
  const apps = useApps();
  const [form, setForm] = useState(EMPTY);
  const send = useSend((request: typeof EMPTY) => post<{ issue: number }>("/api/requests", request));
  const set = (part: Partial<typeof EMPTY>) => setForm({ ...form, ...part });
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate(form, { onSuccess: () => setForm(EMPTY) });
  };
  return (
    <>
      <Band title="New request" note="Say what you want in your own words. The agents ask if something is missing." />
      <Body>
        <Card>
          {send.isSuccess && (
            <p role="status" className="mb-4 font-semibold">
              Sent. It shows on <a href="#/" className="underline">Today</a> in about a minute.
            </p>
          )}
          <form onSubmit={submit} className="max-w-2xl space-y-4">
            <label className="block font-semibold">
              Short title
              <input required maxLength={200} value={form.title} onChange={(e) => set({ title: e.target.value })} className="mt-1 font-normal" />
            </label>
            <label className="block font-semibold">
              What do you want?
              <textarea required rows={8} value={form.want} onChange={(e) => set({ want: e.target.value })} placeholder="Who needs it, what should happen, and why" className="mt-1 font-normal" />
            </label>
            <label className="block font-semibold">
              Which app is it about?
              <select value={form.app} onChange={(e) => set({ app: e.target.value })} className="mt-1 font-normal">
                <option value="">A new one, or I'm not sure</option>
                {apps.data?.map((a) => <option key={a.name}>{a.name}</option>)}
              </select>
            </label>
            <label className="block font-semibold">
              When do you need it? <span className="font-normal text-mute">You can leave this empty.</span>
              <input maxLength={200} value={form.when} onChange={(e) => set({ when: e.target.value })} className="mt-1 font-normal" />
            </label>
            <ErrorNote error={send.error} />
            <Button type="submit" look="yours" disabled={send.isPending}>Send to the factory</Button>
          </form>
        </Card>
      </Body>
    </>
  );
}
