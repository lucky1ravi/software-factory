import { useState, type FormEvent, type ReactNode } from "react";

import { post } from "../../api/client";
import { useProviders, useSend } from "../../api/queries";
import type { Provider, ProviderSettings } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Loading from "../../components/Loading";
import { when } from "../../format";
import { GUIDES, type Guide } from "./guides";

const LINK = "font-semibold underline underline-offset-4";
const MODELS_PAGE = "models";
// GitHub takes a few minutes to run a test. It isn't asked about longer than this.
const WATCH_MS = 5 * 60_000;

type Tone = "good" | "bad" | "wait" | "quiet";

const TONES: Record<Tone, string> = {
  good: "border-ok text-ok",
  bad: "border-attn text-attn",
  wait: "border-primary text-primary",
  quiet: "border-rule text-mute",
};

function Pill({ tone, children }: { tone: Tone; children: ReactNode }) {
  return (
    <span className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border px-2.5 py-0.5 text-sm font-semibold ${TONES[tone]}`}>
      <span aria-hidden="true" className="size-1.5 rounded-full bg-current" />
      {children}
    </span>
  );
}

function state(settings: ProviderSettings, provider: Provider): { tone: Tone; label: string } {
  if (settings.active === provider.id) return { tone: "good", label: "In use" };
  if (provider.logins.every((login) => login.saved === null)) return { tone: "quiet", label: "Not in use" };
  return provider.logins.some((login) => login.saved) ? { tone: "wait", label: "Ready" } : { tone: "quiet", label: "Not set up" };
}

function SideMenu({ settings, current }: { settings: ProviderSettings; current: string }) {
  const item =
    "flex min-h-11 items-center justify-between gap-3 rounded-lg border-l-4 border-transparent px-3 py-2 font-semibold hover:bg-soft aria-[current=page]:border-primary aria-[current=page]:bg-soft";
  const link = (id: string, label: string, side?: ReactNode) => (
    <li key={id}>
      <a href={`#/settings/${id}`} aria-current={current === id ? "page" : undefined} className={item}>
        <span>{label}</span>
        {side}
      </a>
    </li>
  );
  return (
    <nav aria-label="AI providers" className="h-fit rounded-xl border border-rule bg-sheet p-2 lg:sticky lg:top-4">
      <ul>{link(MODELS_PAGE, "Provider and models")}</ul>
      <p className="mt-3 border-t border-rule px-3 pb-1 pt-3 text-xs font-semibold uppercase tracking-wide text-mute">Providers</p>
      <ul>
        {settings.providers.map((provider) => {
          const { tone, label } = state(settings, provider);
          return link(provider.id, provider.name, <Pill tone={tone}>{label}</Pill>);
        })}
      </ul>
    </nav>
  );
}

function Login({ settings, provider, login }: { settings: ProviderSettings; provider: Provider; login: Provider["logins"][number] }) {
  const [value, setValue] = useState("");
  const send = useSend((body: { provider: string; name: string; value: string }) => post("/api/providers/login", body));
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate({ provider: provider.id, name: login.name, value }, { onSuccess: () => setValue("") });
  };
  return (
    <form onSubmit={submit} className="border-t border-rule py-4 first:border-t-0 first:pt-0 last:pb-0">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <label htmlFor={login.name} className="font-semibold">{login.label}</label>
        {login.saved !== null && <Pill tone={login.saved ? "good" : "quiet"}>{login.saved ? "Saved" : "Not saved"}</Pill>}
      </div>
      <p className="mb-2 text-mute">{login.help}</p>
      {settings.can_save_logins && (
        <div className="flex flex-wrap gap-2">
          <input id={login.name} type="password" autoComplete="off" placeholder={login.saved ? "Paste a new one to replace it" : "Paste it here"} value={value} onChange={(e) => setValue(e.target.value)} className="min-w-0 flex-1 basis-64" />
          <Button type="submit" look="plain" disabled={!value.trim() || send.isPending} aria-label={`Save ${login.label}`}>
            Save
          </Button>
        </div>
      )}
      <ErrorNote error={send.error} />
    </form>
  );
}

function ConnectionSettings({ settings, provider }: { settings: ProviderSettings; provider: Provider }) {
  const [typed, setTyped] = useState<Record<string, string>>({});
  const send = useSend((body: { provider: string; values: Record<string, string> }) => post("/api/providers/settings", body));
  const valueOf = (one: Provider["settings"][number]) => typed[one.name] ?? one.value;
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate({ provider: provider.id, values: Object.fromEntries(provider.settings.map((one) => [one.name, valueOf(one)])) });
  };
  return (
    <Card title="Connection settings">
      <form onSubmit={submit} className="space-y-3">
        <div className="grid gap-3 sm:grid-cols-2">
          {provider.settings.map((one) => (
            <label key={one.name} className="block font-semibold">
              {one.label}
              {one.options.length > 0 ? (
                <select value={valueOf(one)} onChange={(e) => setTyped({ ...typed, [one.name]: e.target.value })} className="mt-1 font-normal">
                  {one.options.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                </select>
              ) : (
                <input required value={valueOf(one)} onChange={(e) => setTyped({ ...typed, [one.name]: e.target.value })} className="mt-1 font-normal" />
              )}
              <span className="mt-1 block text-sm font-normal text-mute">{one.help}</span>
            </label>
          ))}
        </div>
        <Button type="submit" look="plain" disabled={!settings.may || send.isPending}>Save settings</Button>
        {send.isSuccess && <p role="status">Saved.</p>}
        <ErrorNote error={send.error} />
      </form>
    </Card>
  );
}

interface TestProps {
  settings: ProviderSettings;
  provider: Provider;
  refresh: () => void;
  refreshing: boolean;
  started: (at: number) => void;
  waiting: boolean;
}

function ConnectionTest({ settings, provider, refresh, refreshing, started, waiting }: TestProps) {
  const test = useSend((body: { provider: string }) => post("/api/providers/test", body));
  const last = provider.test;
  const running = waiting || (last !== null && last.conclusion === "");
  const result: { tone: Tone; label: string } = running
    ? { tone: "wait", label: "Testing" }
    : last === null
      ? { tone: "quiet", label: "Not tested" }
      : last.conclusion === "success"
        ? { tone: "good", label: "The login works" }
        : { tone: "bad", label: "Failed" };
  return (
    <Card title="Connection test">
      <p role="status" className="flex flex-wrap items-center gap-2">
        <Pill tone={result.tone}>{result.label}</Pill>
        <span className="text-mute">
          {running ? "GitHub is running it. This page looks again by itself." : last ? `Last test ${when(last.at)}.` : "It asks the provider one tiny question."}
          {!running && last?.conclusion === "failure" && " The reason is on GitHub, under Actions."}
        </span>
      </p>
      <div className="mt-3 flex flex-wrap gap-2">
        {settings.may && (
          <Button onClick={() => test.mutate({ provider: provider.id }, { onSuccess: () => started(Date.now()) })} disabled={test.isPending || running}>
            Test connection
          </Button>
        )}
        <Button look="plain" onClick={refresh} disabled={refreshing}>
          {refreshing ? "Refreshing…" : "Refresh"}
        </Button>
      </div>
      <ErrorNote error={test.error} />
    </Card>
  );
}

function SetupGuide({ guide }: { guide: Guide }) {
  return (
    <div className="space-y-5">
      <Card title="Before you start">
        <ul className="list-disc space-y-1 pl-5">
          {guide.needs.map((need) => <li key={need}>{need}</li>)}
        </ul>
        <p className="mt-3 font-semibold">Never paste a login into a chat, a file or a request.</p>
      </Card>
      <Card title="Steps">
        <ol>
          {guide.steps.map((step, index) => (
            <li key={step.title} className="flex gap-4 border-t border-rule py-4 first:border-t-0 first:pt-0 last:pb-0">
              <span aria-hidden="true" className="flex size-8 shrink-0 items-center justify-center rounded-full bg-primary font-semibold text-primaryink">{index + 1}</span>
              <div className="min-w-0 flex-1 space-y-2">
                <h3>{step.title}</h3>
                {step.lines.map((line) => <p key={line} className="max-w-[70ch]">{line}</p>)}
                {step.command && <pre className="overflow-x-auto rounded-lg bg-soft px-3 py-2"><code>{step.command}</code></pre>}
                {step.link && <p><a href={step.link.href} target="_blank" rel="noreferrer noopener" className={LINK}>{step.link.label}</a></p>}
                {step.picture && <img src={step.picture.src} alt={step.picture.alt} loading="lazy" className="max-w-full rounded-lg border border-rule" />}
              </div>
            </li>
          ))}
        </ol>
      </Card>
      <Card title="Good to know">
        <ul className="list-disc space-y-2 pl-5">
          {guide.notes.map((note) => <li key={note} className="max-w-[75ch]">{note}</li>)}
        </ul>
      </Card>
      <Card title="If something goes wrong">
        <dl>
          {guide.problems.map((problem) => (
            <div key={problem.says} className="grid gap-1 border-t border-rule py-2 first:border-t-0 sm:grid-cols-[18rem_1fr] sm:gap-4">
              <dt className="font-semibold">{problem.says}</dt>
              <dd>{problem.todo}</dd>
            </div>
          ))}
        </dl>
      </Card>
    </div>
  );
}

function ProviderPanel(props: Omit<TestProps, "started" | "waiting"> & { waiting: boolean; started: TestProps["started"] }) {
  const { settings, provider } = props;
  const [view, setView] = useState<"connect" | "guide">("connect");
  const guide = GUIDES[provider.id];
  const { tone, label } = state(settings, provider);
  const tab = "min-h-10 border-b-2 border-transparent px-3 font-semibold text-mute hover:text-ink aria-pressed:border-primary aria-pressed:text-ink";
  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-rule bg-sheet px-4 pt-4 sm:px-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2>{provider.name}</h2>
          <Pill tone={tone}>{label}</Pill>
        </div>
        <p className="mt-1 text-mute">{provider.about}</p>
        <div className="mt-3 flex gap-2">
          <button type="button" aria-pressed={view === "connect"} onClick={() => setView("connect")} className={tab}>Connection</button>
          {guide && <button type="button" aria-pressed={view === "guide"} onClick={() => setView("guide")} className={tab}>Setup guide</button>}
        </div>
      </section>
      {view === "guide" && guide ? (
        <SetupGuide guide={guide} />
      ) : (
        <>
          <Card title="Sign in">
            <p className="mb-4 text-mute">
              {provider.logins.length > 1 ? "One of these is enough. " : ""}A login is saved as a GitHub secret and never shown again.
            </p>
            {provider.logins.map((login) => (
              <Login key={login.name} settings={settings} provider={provider} login={login} />
            ))}
            {settings.may && !settings.can_save_logins && (
              <p className="mt-3">
                This computer can't save a login. Add it on{" "}
                <a href={settings.secrets_page} target="_blank" rel="noreferrer noopener" className={LINK}>GitHub's secrets page</a>
                , under the name {provider.logins.map((login) => login.name).join(" or ")}.
              </p>
            )}
          </Card>
          {provider.settings.length > 0 && <ConnectionSettings settings={settings} provider={provider} />}
          <ConnectionTest {...props} />
        </>
      )}
    </div>
  );
}

function Models({ settings }: { settings: ProviderSettings }) {
  const [active, setActive] = useState(settings.active);
  const [picked, setPicked] = useState<Record<string, string>>({});
  const send = useSend((body: { active: string; models: Record<string, string> }) => post("/api/providers", body));
  const provider = settings.providers.find((one) => one.id === active) ?? settings.providers[0];
  if (!provider) return null;
  const modelOf = (agent: ProviderSettings["agents"][number]) => picked[agent.name] ?? agent.model;
  const fill = (model: (usual: string) => string) =>
    setPicked(Object.fromEntries(settings.agents.map((agent) => [agent.name, model(agent.usual)])));
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate({ active, models: Object.fromEntries(settings.agents.map((agent) => [agent.name, modelOf(agent)])) });
  };
  const cheapest = provider.models[0];
  const strongest = provider.models[provider.models.length - 1];
  return (
    <form onSubmit={submit} className="space-y-5">
      <Card title="Provider in use">
        <fieldset className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          <legend className="sr-only">Provider in use</legend>
          {settings.providers.map((one) => (
            <label key={one.id} className="flex cursor-pointer gap-3 rounded-lg border border-rule p-3 has-checked:border-primary has-checked:bg-soft">
              <input type="radio" name="provider" value={one.id} checked={active === one.id} onChange={() => setActive(one.id)} className="mt-1 w-auto" />
              <span>
                <span className="block font-semibold">{one.name}</span>
                <span className="block text-sm text-mute">{one.about}</span>
              </span>
            </label>
          ))}
        </fieldset>
      </Card>
      <Card title="Model of each agent">
        <div className="flex flex-wrap gap-2">
          <Button look="plain" onClick={() => fill((usual) => usual)}>Usual models</Button>
          {cheapest && <Button look="plain" onClick={() => fill(() => cheapest.id)}>All cheapest</Button>}
          {strongest && <Button look="plain" onClick={() => fill(() => strongest.id)}>All strongest</Button>}
        </div>
        <p className="mt-2 text-mute">A model other than the usual one hasn't passed that agent's tests.</p>
        <ul className="mt-2">
          {settings.agents.map((agent) => (
            <li key={agent.name} className="border-t border-rule py-2 first:border-t-0">
              <label className="flex flex-wrap items-center justify-between gap-2">
                <span className="flex items-center gap-2 font-semibold">
                  {agent.title}
                  {modelOf(agent) !== agent.usual && <Pill tone="wait">Changed</Pill>}
                </span>
                <select value={modelOf(agent)} onChange={(e) => setPicked({ ...picked, [agent.name]: e.target.value })} className="w-full sm:w-72">
                  {provider.models.map((model) => (
                    <option key={model.id} value={model.id}>{model.name}{model.id === agent.usual ? ", usual" : ""}</option>
                  ))}
                </select>
              </label>
            </li>
          ))}
        </ul>
      </Card>
      <div className="sticky bottom-0 flex flex-wrap items-center gap-3 rounded-xl border border-rule bg-sheet p-3">
        <Button type="submit" disabled={!settings.may || send.isPending}>Save</Button>
        {!settings.may && <p className="font-semibold">Only an approver can change this.</p>}
        {send.isSuccess && <p role="status">Saved. The next step uses it.</p>}
        <ErrorNote error={send.error} />
      </div>
    </form>
  );
}

export default function SettingsPage({ section }: { section: string | null }) {
  // The test that was started here and hasn't been seen to end.
  const [asked, setAsked] = useState<{ provider: string; at: number } | null>(null);
  const settings = useProviders(asked);
  if (!settings.data) return <Loading error={settings.error} />;
  const data = settings.data;
  const provider = data.providers.find((one) => one.id === (section ?? data.active));
  const current = provider?.id ?? MODELS_PAGE;
  const last = provider?.test;
  const waiting = asked !== null && asked.provider === current && !(last && last.conclusion && Date.parse(last.at) >= asked.at - 60_000) && Date.now() - asked.at < WATCH_MS;
  return (
    <>
      <Band title="AI providers" note="Which AI the agents use, and which model each agent gets." />
      <Body>
        <div className="grid items-start gap-5 lg:grid-cols-[17rem_minmax(0,1fr)]">
          <SideMenu settings={data} current={current} />
          {provider ? (
            <ProviderPanel
              key={provider.id}
              settings={data}
              provider={provider}
              refresh={() => void settings.refetch()}
              refreshing={settings.isFetching}
              waiting={waiting}
              started={(at) => setAsked({ provider: provider.id, at })}
            />
          ) : (
            <Models settings={data} />
          )}
        </div>
      </Body>
    </>
  );
}
