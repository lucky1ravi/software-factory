import { useState, type FormEvent } from "react";

import { post } from "../../api/client";
import { useApps, useSend } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Estimate from "./Estimate";
import { KINDS, MOST_BYTES, readFiles } from "./readFiles";
import { useDraft } from "./useDraft";

const EMPTY = { title: "", want: "", app: "", when: "", links: "", plan_first: false };

type Filled = typeof EMPTY & { files: File[] };

export default function NewRequestPage() {
  const apps = useApps();
  const [form, setForm] = useDraft("new-request", EMPTY);
  const [files, setFiles] = useState<File[]>([]);
  // A new key empties the file box, which React can't set by itself.
  const [sent, setSent] = useState(0);
  const tooLarge = files.reduce((sum, file) => sum + file.size, 0) > MOST_BYTES;
  const send = useSend(async ({ files, links, ...request }: Filled) =>
    post<{ issue: number }>("/api/requests", {
      ...request,
      links: links.split("\n").map((link) => link.trim()).filter(Boolean),
      files: await readFiles(files),
    }),
  );
  const set = (part: Partial<typeof EMPTY>) => setForm({ ...form, ...part });
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate(
      { ...form, files },
      {
        onSuccess: () => {
          setForm(EMPTY);
          setFiles([]);
          setSent((count) => count + 1);
        },
      },
    );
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
            <p className="text-mute">
              Your app isn't in the list? <a href="#/connect" className="font-semibold underline">Connect an existing app</a>.
            </p>
            <label className="block font-semibold">
              Files <span className="font-normal text-mute">Requirement documents, screen pictures, brand. 4 MB in all.</span>
              <input key={sent} type="file" multiple accept={KINDS} onChange={(e) => setFiles([...(e.target.files ?? [])])} className="mt-1 font-normal" />
            </label>
            {tooLarge && (
              <p role="alert" className="font-semibold">
                These files are over 4 MB together. Remove one, or make the pictures smaller.
              </p>
            )}
            <label className="block font-semibold">
              Links <span className="font-normal text-mute">Apps like the one you want, one on each line. The text of the first 5 pages is read for the agents. Pages behind a sign-in, and Figma, can't be read.</span>
              <textarea rows={2} value={form.links} onChange={(e) => set({ links: e.target.value })} placeholder="https://" className="mt-1 font-normal" />
            </label>
            <label className="flex items-start gap-2">
              <input type="checkbox" checked={form.plan_first} onChange={(e) => set({ plan_first: e.target.checked })} className="mt-1 w-auto" />
              <span>
                <span className="font-semibold">This is a large product: plan it first</span>
                <span className="block text-mute">You get modules and releases to approve. Then you build one module at a time.</span>
              </span>
            </label>
            <label className="block font-semibold">
              When do you need it? <span className="font-normal text-mute">You can leave this empty.</span>
              <input maxLength={200} value={form.when} onChange={(e) => set({ when: e.target.value })} className="mt-1 font-normal" />
            </label>
            <ErrorNote error={send.error} />
            <Button type="submit" look="yours" disabled={send.isPending || tooLarge}>Send to the factory</Button>
          </form>
        </Card>
        <Estimate />
      </Body>
    </>
  );
}
