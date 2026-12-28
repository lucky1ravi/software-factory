import { useState, type FormEvent } from "react";

import { post } from "../../api/client";
import { useProviders, useSend } from "../../api/queries";
import type { Provider, ProviderSettings } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Loading from "../../components/Loading";
import Markdown from "../../components/Markdown";
import { when } from "../../format";

const LINK = "underline underline-offset-4";

/** A guide names its pictures "images/name.png"; the app serves those and no others. */
function guidePicture(src: string): string | null {
  const name = /^images\/([a-z0-9-]+\.png)$/.exec(src)?.[1];
  return name ? `/api/guide-pictures/${name}` : null;
}

function Login({ settings, provider, login }: { settings: ProviderSettings; provider: Provider; login: Provider["logins"][number] }) {
  const [value, setValue] = useState("");
  const send = useSend((body: { provider: string; name: string; value: string }) => post("/api/providers/login", body));
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate({ provider: provider.id, name: login.name, value }, { onSuccess: () => setValue("") });
  };
  return (
    <form onSubmit={submit} className="space-y-2">
      <label className="block font-semibold">
        {login.label}{" "}
        <span className="font-normal text-mute">
          {login.saved === null ? "" : login.saved ? "Saved." : "Not saved."} {login.help}
        </span>
        {settings.can_save_logins && (
          <input type="password" autoComplete="off" value={value} onChange={(e) => setValue(e.target.value)} className="mt-1 font-normal" />
        )}
      </label>
      {settings.can_save_logins && (
        <Button type="submit" look="plain" disabled={!value.trim() || send.isPending}>
          Save {login.label}
        </Button>
      )}
      <ErrorNote error={send.error} />
    </form>
  );
}

function ProviderCard({ settings, provider }: { settings: ProviderSettings; provider: Provider }) {
  const test = useSend((body: { provider: string }) => post("/api/providers/test", body));
  const active = settings.active === provider.id;
  const last = provider.test;
  return (
    <Card title={provider.name}>
      {active && <p className="mb-3">In use.</p>}
      <details className="mb-4">
        <summary className={LINK}>How to set this up</summary>
        <div className="mt-2 max-w-2xl">
          <Markdown text={provider.guide} picture={guidePicture} />
        </div>
      </details>
      <div className="max-w-2xl space-y-4">
        <p className="text-mute">One of these logins is enough. It is saved as a GitHub secret and never shown again.</p>
        {provider.logins.map((login) => (
          <Login key={login.name} settings={settings} provider={provider} login={login} />
        ))}
        {settings.may && !settings.can_save_logins && (
          <p>
            This computer can't save a login. Add it on{" "}
            <a href={settings.secrets_page} target="_blank" rel="noreferrer noopener" className={LINK}>
              GitHub's secrets page
            </a>
            , under the name {provider.logins.map((login) => login.name).join(" or ")}.
          </p>
        )}
        {settings.may && active && (
          <Button onClick={() => test.mutate({ provider: provider.id })} disabled={test.isPending}>
            Test connection
          </Button>
        )}
        {test.isSuccess && <p role="status">The test is started. It takes a few minutes. Reload to see how it ended.</p>}
        <ErrorNote error={test.error} />
        {last && (
          <p className={last.conclusion === "failure" ? "text-warn" : "text-mute"}>
            Last test, {when(last.at)}:{" "}
            {last.conclusion === "success" ? "the login works." : last.conclusion === "" ? "still running." : "it failed. See the run on GitHub, under Actions."}
          </p>
        )}
      </div>
    </Card>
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
    <Card title="Provider and models">
      <form onSubmit={submit} className="max-w-2xl space-y-4">
        <label className="block font-semibold">
          Provider in use
          <select value={active} onChange={(e) => { setActive(e.target.value); setPicked({}); }} className="mt-1 font-normal">
            {settings.providers.map((one) => <option key={one.id} value={one.id}>{one.name}</option>)}
          </select>
        </label>
        <div className="flex flex-wrap gap-2">
          <Button look="plain" onClick={() => fill((usual) => usual)}>Usual models</Button>
          {cheapest && <Button look="plain" onClick={() => fill(() => cheapest.id)}>All cheapest</Button>}
          {strongest && <Button look="plain" onClick={() => fill(() => strongest.id)}>All strongest</Button>}
        </div>
        <p className="text-mute">A model other than the usual one hasn't passed that agent's tests.</p>
        <ul>
          {settings.agents.map((agent) => (
            <li key={agent.name} className="border-t border-rule py-2 first:border-t-0">
              <label className="flex flex-wrap items-center justify-between gap-2">
                <span className="font-semibold">{agent.title}</span>
                <select value={modelOf(agent)} onChange={(e) => setPicked({ ...picked, [agent.name]: e.target.value })} className="w-auto">
                  {provider.models.map((model) => (
                    <option key={model.id} value={model.id}>{model.name}{model.id === agent.usual ? ", usual" : ""}</option>
                  ))}
                </select>
              </label>
            </li>
          ))}
        </ul>
        {!settings.may && <p className="font-semibold">Only an approver can change this.</p>}
        <Button type="submit" disabled={!settings.may || send.isPending}>Save</Button>
        {send.isSuccess && <p role="status">Saved. The next step uses it.</p>}
        <ErrorNote error={send.error} />
      </form>
    </Card>
  );
}

export default function SettingsPage() {
  const settings = useProviders();
  if (!settings.data) return <Loading error={settings.error} />;
  return (
    <>
      <Band title="AI providers" note="Which AI the agents use, and which model each agent gets." />
      <Body>
        {settings.data.providers.map((provider) => (
          <ProviderCard key={provider.id} settings={settings.data} provider={provider} />
        ))}
        <Models settings={settings.data} />
      </Body>
    </>
  );
}
