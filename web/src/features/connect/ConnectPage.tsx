import { useState, type FormEvent } from "react";

import { post } from "../../api/client";
import { useConnectOptions, useSend } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Loading from "../../components/Loading";

const EMPTY = { name: "", repo: "", about: "", today: "", health: "", client: "", consent: "", personal_data: false };

const LANGUAGES: Record<string, string> = {
  "java-spring": "Java with Spring",
  python: "Python",
  "react-typescript": "React with TypeScript",
};

export default function ConnectPage() {
  const options = useConnectOptions();
  const [form, setForm] = useState(EMPTY);
  const [rules, setRules] = useState<string[]>([]);
  const send = useSend((body: typeof EMPTY & { rules: string[] }) => post<{ url: string }>("/api/apps", body));
  const set = (part: Partial<typeof EMPTY>) => setForm({ ...form, ...part });
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate({ ...form, rules });
  };
  if (!options.data) return <Loading error={options.error} />;
  const { private: hidden, may } = options.data;
  return (
    <>
      <Band title="Connect an existing app" note="Tell the factory about an app you already have. You read the change and merge it on GitHub." />
      <Body>
        <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,48rem)_minmax(0,1fr)]">
        <Card>
          {!hidden && (
            <p className="mb-4 max-w-2xl rounded-lg bg-warnsoft px-4 py-3 font-medium text-warn">
              The factory's repository is public. Everyone can read what you write here: no client names and nothing confidential.
            </p>
          )}
          {!may && <p className="mb-4 font-semibold">Only an approver can connect an app.</p>}
          {send.data && (
            <p role="status" className="mb-4 max-w-2xl font-semibold">
              Written.{" "}
              <a href={send.data.url} target="_blank" rel="noreferrer noopener" className="underline">
                Read the change and merge it on GitHub
              </a>
              . Then give the factory's APPS_TOKEN access to your app's repository, and start this app again (on the web, publish it again) to see it in the list.
            </p>
          )}
          <form onSubmit={submit} className="max-w-2xl space-y-4">
            <label className="block font-semibold">
              Name of the app
              <input required minLength={3} maxLength={40} value={form.name} onChange={(e) => set({ name: e.target.value })} className="mt-1 font-normal" />
            </label>
            <label className="block font-semibold">
              Its repository on GitHub <span className="font-normal text-mute">As owner/name. A private one, or a private copy.</span>
              <input required maxLength={200} value={form.repo} onChange={(e) => set({ repo: e.target.value })} className="mt-1 font-normal" />
            </label>
            <label className="block font-semibold">
              What is it for? <span className="font-normal text-mute">One or two lines.</span>
              <input required maxLength={300} value={form.about} onChange={(e) => set({ about: e.target.value })} className="mt-1 font-normal" />
            </label>
            <label className="block font-semibold">
              What does it do today? <span className="font-normal text-mute">Who uses it, its main screens and rules. The agents read this.</span>
              <textarea required rows={8} maxLength={20000} value={form.today} onChange={(e) => set({ today: e.target.value })} className="mt-1 font-normal" />
            </label>
            <fieldset>
              <legend className="font-semibold">Written in</legend>
              {options.data.rules.map((rule) => (
                <label key={rule} className="mr-5 inline-flex items-center gap-2">
                  <input
                    type="checkbox"
                    className="w-auto"
                    checked={rules.includes(rule)}
                    onChange={(e) => setRules(e.target.checked ? [...rules, rule] : rules.filter((one) => one !== rule))}
                  />
                  {LANGUAGES[rule] ?? rule}
                </label>
              ))}
            </fieldset>
            <label className="flex items-center gap-2 font-semibold">
              <input type="checkbox" className="w-auto" checked={form.personal_data} onChange={(e) => set({ personal_data: e.target.checked })} />
              It holds personal data
            </label>
            <label className="block font-semibold">
              Health address <span className="font-normal text-mute">Starts with https://. You can leave this empty.</span>
              <input maxLength={300} value={form.health} onChange={(e) => set({ health: e.target.value })} className="mt-1 font-normal" />
            </label>
            {hidden && (
              <>
                <label className="block font-semibold">
                  Client <span className="font-normal text-mute">Leave empty for your own app.</span>
                  <input maxLength={100} value={form.client} onChange={(e) => set({ client: e.target.value })} className="mt-1 font-normal" />
                </label>
                {form.client && (
                  <label className="block font-semibold">
                    Where is their written permission recorded? <span className="font-normal text-mute">Without it, runs wait.</span>
                    <input maxLength={300} value={form.consent} onChange={(e) => set({ consent: e.target.value })} className="mt-1 font-normal" />
                  </label>
                )}
              </>
            )}
            <ErrorNote error={send.error} />
            <Button type="submit" disabled={!may || send.isPending}>Write the change</Button>
          </form>
        </Card>
        <Card title="Before agents write code">
          <p className="max-w-2xl">
            After this, agents can do requirements, screens and design for the app. To write code, they also need
            the app's build and test commands in the list of apps (its <code>code</code> part). Somebody adds that by hand.
          </p>
        </Card>
        </div>
      </Body>
    </>
  );
}
