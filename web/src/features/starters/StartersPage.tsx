import type { ReactNode } from "react";

import { useStarters } from "../../api/queries";
import type { Starter } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import { BUTTON, LOOKS } from "../../components/Button";
import Card from "../../components/Card";
import Icon, { type IconName } from "../../components/Icon";
import Loading from "../../components/Loading";
import { modelName } from "../../format";
import { productLink } from "../../router";
import Stack from "./Stack";

/** One of the starters, to pick. Its details are under them all. */
function Pick({ one, on }: { one: Starter; on: boolean }) {
  return (
    <a
      href={`#/starters/${one.id}`}
      aria-current={on ? "true" : undefined}
      className="flex items-center gap-3 rounded-xl border border-rule bg-sheet p-3 shadow-card transition-colors hover:border-edge aria-[current=true]:border-primary aria-[current=true]:bg-chosen"
    >
      <span className={`grid size-9 shrink-0 place-items-center rounded-lg ${on ? "bg-primary text-primaryink" : "bg-soft text-mute"}`}>
        <Icon name={one.picture as IconName} />
      </span>
      <span className="min-w-0 leading-snug font-semibold">{one.title}</span>
    </a>
  );
}

function Points({ icon, tone, points }: { icon: IconName; tone: string; points: string[] }) {
  return (
    <ul className="space-y-2">
      {points.map((point) => (
        <li key={point} className="flex gap-2.5">
          <Icon name={icon} size={18} className={`mt-0.5 shrink-0 ${tone}`} />
          <span>{point}</span>
        </li>
      ))}
    </ul>
  );
}

function Fact({ name, children }: { name: string; children: ReactNode }) {
  return (
    <div>
      <dt className="text-sm text-mute">{name}</dt>
      <dd>{children}</dd>
    </div>
  );
}

function Products({ names }: { names: string[] }) {
  if (names.length === 0) return <>None yet</>;
  return (
    <ul className="flex flex-wrap gap-x-3 gap-y-1">
      {names.map((name) => (
        <li key={name}>
          <a href={productLink(name)} className="link">{name}</a>
        </li>
      ))}
    </ul>
  );
}

function Details({ one }: { one: Starter }) {
  const start = !one.by_hand && (
    <a href={`#/new/${one.id}`} className={`${BUTTON} ${LOOKS.main}`}>
      Start a product with it
    </a>
  );
  return (
    <>
      <Card title={one.title} about={one.in_short} tools={start}>
        <dl className="grid gap-x-8 gap-y-4 border-t border-rule pt-4 @3xl/main:grid-cols-3">
          <Fact name="Where it runs">{one.runs}</Fact>
          <Fact name="What it costs to run">{one.cost}</Fact>
          {one.products && <Fact name="Products made with it"><Products names={one.products} /></Fact>}
        </dl>
      </Card>
      <div className="grid items-start gap-5 @5xl/main:grid-cols-2">
        <div className="space-y-5">
          <Card title="Tech stack" about="The versions are read from the starter itself.">
            <Stack tools={one.stack.map((tool) => ({ ...tool, version: tool.version.startsWith("claude-") ? modelName(tool.version) : tool.version }))} />
          </Card>
          <Card title="For developers">
            <dl className="space-y-3">
              <Fact name="Its folder in the factory"><code>{one.folder}</code></Fact>
              <Fact name="Start it on your computer"><code className="block rounded-lg bg-soft px-3 py-2 wrap-anywhere">{one.start}</code></Fact>
            </dl>
          </Card>
        </div>
        <div className="space-y-5">
          <Card title="When to choose it">
            <Points icon="check" tone="text-ok" points={one.good_for} />
            <h3 className="mt-5 mb-2">Choose another one for</h3>
            <Points icon="close" tone="text-mute" points={one.not_for} />
          </Card>
          <Card title="There from the first day">
            <dl className="grid gap-x-8 gap-y-3 @3xl/main:grid-cols-2">
              {one.ready.map((part) => (
                <div key={part.title}>
                  <dt className="font-semibold">{part.title}</dt>
                  <dd className="text-mute">{part.text}</dd>
                </div>
              ))}
            </dl>
          </Card>
          <Card title="Not there yet">
            <Points icon="warning" tone="text-warn" points={one.missing} />
          </Card>
        </div>
      </div>
    </>
  );
}

/** What a new product can be made from, one starter at a time. */
export default function StartersPage({ picked }: { picked: string | null }) {
  const starters = useStarters();
  if (!starters.data) return <Loading error={starters.error} />;
  const all = starters.data;
  const one = all.find((starter) => starter.id === picked) ?? all[0];
  return (
    <>
      <Band title="Starters" note="Every new product begins as a copy of one of these. Pick one to see what is in it." />
      <Body>
        {one ? (
          <>
            <nav aria-label="Starters" className="grid gap-2 @lg/main:grid-cols-2 @3xl/main:grid-cols-3 @6xl/main:grid-cols-5">
              {all.map((starter) => <Pick key={starter.id} one={starter} on={starter === one} />)}
            </nav>
            <Details key={one.id} one={one} />
          </>
        ) : (
          <p>This copy of the factory has no starters.</p>
        )}
      </Body>
    </>
  );
}
