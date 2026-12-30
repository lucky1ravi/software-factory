import { useEffect, useState, type FormEvent } from "react";

import { post } from "../../api/client";
import { useApps, useHome, useSend } from "../../api/queries";
import AppKind from "../../components/AppKind";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Icon from "../../components/Icon";
import Note from "../../components/Note";
import Estimate from "./Estimate";
import { KINDS, MOST_BYTES, readFiles } from "./readFiles";
import { useDraft } from "./useDraft";

const EMPTY = { title: "", want: "", app: "", when: "", links: "", plan_first: false, new_app_name: "", new_app_kind: "", users: "", speed: "", personal: "" };
/** The choice in the app list that asks for a new one. It is never sent as an app. */
const NEW_APP = "+new";
/** The choice for a change to two or more apps. It is never sent as an app either. */
const SEVERAL = "+several";

type Filled = Omit<typeof EMPTY, "users" | "speed" | "personal"> & { files: File[]; apps: string[] };

/** What a new product has to live with. A design that doesn't know it can only guess. */
const NEEDS = [
  { key: "users", ask: "How many people will use it?", example: "About 20 staff, 500 customers a day" },
  { key: "speed", ask: "How fast must it be?", example: "A screen opens within 2 seconds" },
  { key: "personal", ask: "What will it keep about people?", example: "Names and phone numbers. Nothing about health" },
] as const;

/** The request's text, with the answers that were given under it. */
function withNeeds(form: Pick<typeof EMPTY, "want" | "users" | "speed" | "personal">): string {
  const said = NEEDS.filter(({ key }) => form[key].trim()).map(({ key, ask }) => `- ${ask} ${form[key].trim()}`);
  return said.length ? `${form.want}\n\n## Size, speed and personal data\n\n${said.join("\n")}` : form.want;
}

const HINT = "font-normal text-mute";
const BOX = "rounded-xl bg-soft p-4";

interface Props {
  /** The kind of a new app that was picked on the page about the starters. */
  kind?: string | null;
}

export default function NewRequestPage({ kind = null }: Props) {
  const apps = useApps();
  const home = useHome();
  const [form, setForm] = useDraft("new-request", EMPTY);
  useEffect(() => {
    // What was typed before stays. Only the kind is new.
    if (kind) setForm({ ...form, app: NEW_APP, new_app_kind: kind });
  }, [kind]);
  const [files, setFiles] = useState<File[]>([]);
  // In the order in which they were ticked, which is the order in which they are built.
  const [chosen, setChosen] = useState<string[]>([]);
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
  const isNew = form.app === NEW_APP;
  const isSeveral = form.app === SEVERAL;
  const connected = apps.data?.filter((app) => app.has_code) ?? [];
  const tick = (name: string) =>
    setChosen((before) => (before.includes(name) ? before.filter((one) => one !== name) : [...before, name]));
  const submit = (event: FormEvent) => {
    event.preventDefault();
    const named = isNew && form.new_app_kind;
    const { users, speed, personal, ...rest } = form;
    send.mutate(
      {
        ...rest,
        // Asked only for something new, so an answer left from before isn't sent along.
        want: isNew || form.plan_first ? withNeeds({ want: form.want, users, speed, personal }) : form.want,
        app: isNew || isSeveral ? "" : form.app,
        apps: isSeveral ? chosen : [],
        new_app_name: named ? form.new_app_name : "",
        new_app_kind: named ? form.new_app_kind : "",
        files,
      },
      {
        onSuccess: () => {
          setForm(EMPTY);
          setFiles([]);
          setChosen([]);
          setSent((count) => count + 1);
        },
      },
    );
  };
  return (
    <>
      <Band title="New request" note="Say what you want in your own words. The agents ask if something is missing." />
      <Body>
        {home.data?.public && (
          <Note>
            <span className="font-semibold">Anyone can read what you send.</span> This factory's repository is public on GitHub, so your words, files and links are too. Don't add client material or anything private.
          </Note>
        )}
        <div className="grid items-start gap-5 @6xl/main:grid-cols-[minmax(0,1fr)_minmax(0,22rem)]">
          <Card>
            {/* Two columns, so that a wide screen shows the whole form: what you want, then about it. */}
            <form onSubmit={submit} className="grid items-start gap-x-8 gap-y-5 @4xl/main:grid-cols-2">
              <div className="space-y-5">
                <label className="block font-semibold">
                  Short title
                  <input required maxLength={200} value={form.title} onChange={(e) => set({ title: e.target.value })} className="mt-1 font-normal" />
                </label>
                <label className="block font-semibold">
                  What do you want?
                  <textarea required rows={10} value={form.want} onChange={(e) => set({ want: e.target.value })} placeholder="Who needs it, what should happen, and why" className="mt-1 font-normal" />
                </label>
                <label className="block font-semibold">
                  Links <span className={HINT}>Apps like the one you want, one on each line. The text of the first 5 pages is read for the agents. Pages behind a sign-in, and Figma, can't be read.</span>
                  <textarea rows={2} value={form.links} onChange={(e) => set({ links: e.target.value })} placeholder="https://" className="mt-1 font-normal" />
                </label>
              </div>
              <div className="space-y-5">
                <div>
                  <label className="block font-semibold">
                    Which app is it about?
                    <select value={form.app} onChange={(e) => set({ app: e.target.value })} className="mt-1 font-normal">
                      <option value="">I'm not sure</option>
                      <option value={NEW_APP}>A new app: create it for me</option>
                      {(connected.length > 1 || isSeveral) && <option value={SEVERAL}>Two or more apps together</option>}
                      {apps.data?.map((a) => <option key={a.name}>{a.name}</option>)}
                    </select>
                  </label>
                  <p className="mt-1.5 text-sm text-mute">Your app isn't in the list? <a href="#/connect" className="link">Connect an existing app</a>.</p>
                </div>
                {isSeveral && (
                  <fieldset className={`${BOX} space-y-2`}>
                    <legend className="sr-only">Which apps, in the order to build them</legend>
                    <p aria-hidden="true" className="font-semibold">Which apps, in the order to build them</p>
                    <p className="text-mute">Tick first the app that offers something to the others, such as the server before the screen. You approve one agreement between them before any code is written.</p>
                    {connected.map((app) => (
                      <label key={app.name} className="flex min-h-8 cursor-pointer items-center gap-2.5">
                        <input type="checkbox" checked={chosen.includes(app.name)} onChange={() => tick(app.name)} />
                        <span className="font-semibold">{app.name}</span>
                        {chosen.includes(app.name) && <span className="text-mute">built {["first", "second", "third", "fourth"][chosen.indexOf(app.name)] ?? "later"}</span>}
                      </label>
                    ))}
                  </fieldset>
                )}
                {isNew && (
                  <div className={`${BOX} space-y-3`}>
                    <AppKind value={form.new_app_kind} onChange={(new_app_kind) => set({ new_app_kind })} />
                    <label className="flex cursor-pointer items-start gap-2.5">
                      <input type="radio" name="app-kind" checked={!form.new_app_kind} onChange={() => set({ new_app_kind: "" })} className="mt-0.5" />
                      <span>
                        <span className="font-semibold">I don't know yet</span>
                        <span className="block text-mute">You choose after you have read the design.</span>
                      </span>
                    </label>
                    {form.new_app_kind && (
                      <>
                        <label className="block font-semibold">
                          Name of the new app
                          <input required minLength={3} maxLength={40} pattern="[A-Za-z][A-Za-z0-9 \-]*[A-Za-z0-9]" title="Letters, numbers, spaces or hyphens" value={form.new_app_name} onChange={(e) => set({ new_app_name: e.target.value })} className="mt-1 font-normal" />
                        </label>
                        <p className="text-mute">Its repository is public: anyone can read its code and documents, so GitHub runs its checks free of charge. Keep anything confidential out. Client work is always made private.</p>
                        <p className="text-mute">The factory creates it by itself once you approve the design.</p>
                      </>
                    )}
                  </div>
                )}
                {(isNew || form.plan_first) && (
                  <fieldset className="space-y-3">
                    <legend className="font-semibold">About the new product</legend>
                    <p className="text-mute">You can leave these empty. The agents ask you about what is missing.</p>
                    {NEEDS.map(({ key, ask, example }) => (
                      <label key={key} className="block font-semibold">
                        {ask}
                        <input maxLength={300} value={form[key]} onChange={(e) => set({ [key]: e.target.value })} placeholder={example} className="mt-1 font-normal" />
                      </label>
                    ))}
                  </fieldset>
                )}
                <label className="block font-semibold">
                  Files <span className={HINT}>Requirement documents, screen pictures, brand. 4 MB in all.</span>
                  <input key={sent} type="file" multiple accept={KINDS} onChange={(e) => setFiles([...(e.target.files ?? [])])} className="mt-1 font-normal" />
                </label>
                {tooLarge && (
                  <p role="alert" className="font-semibold">
                    These files are over 4 MB together. Remove one, or make the pictures smaller.
                  </p>
                )}
                <label className="flex cursor-pointer items-start gap-2.5">
                  <input type="checkbox" checked={form.plan_first} onChange={(e) => set({ plan_first: e.target.checked })} className="mt-0.5" />
                  <span>
                    <span className="font-semibold">This is a large product: plan it first</span>
                    <span className="block text-mute">You get modules and releases to approve. Then you build one module at a time.</span>
                  </span>
                </label>
                <label className="block font-semibold">
                  When do you need it? <span className={HINT}>You can leave this empty.</span>
                  <input maxLength={200} value={form.when} onChange={(e) => set({ when: e.target.value })} className="mt-1 font-normal" />
                </label>
              </div>
              <div className="flex flex-wrap items-center gap-3 border-t border-rule pt-4 @4xl/main:col-span-2">
                <ErrorNote error={send.error} />
                <Button type="submit" disabled={send.isPending || tooLarge || (isSeveral && (chosen.length < 2 || chosen.length > 4))}>
                  <Icon name="send" size={18} />
                  Send to the factory
                </Button>
                {/* Beside the button, where the person is looking: at the top of a long form it is out of sight. */}
                {send.isSuccess && (
                  <p role="status" className="font-semibold">
                    Sent. It shows on <a href="#/" className="link">Today</a> in about a minute.
                  </p>
                )}
              </div>
            </form>
          </Card>
          <Estimate />
        </div>
      </Body>
    </>
  );
}
