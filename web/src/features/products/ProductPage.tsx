import { useApps, useProducts, useReleases, useRuns, useTickets } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import DataTable from "../../components/DataTable";
import Figures from "../../components/Figures";
import Loading from "../../components/Loading";
import Tabs from "../../components/Tabs";
import { usd, when } from "../../format";
import { productLink, PRODUCT_TABS, runLink, type ProductTab } from "../../router";
import { doing, RUN_COLUMNS, STATE_FILTER, StateMark, useRunPages } from "../requests/runs";
import Modules from "../today/Modules";
import { allProducts } from "../today/products";
import Releases from "../today/Releases";
import StarterFixes from "../today/StarterFixes";
import CompareCard from "./CompareCard";
import Development from "./Development";
import OwnerCard from "./OwnerCard";
import ReleaseList from "./ReleaseList";

const TABS = {
  overview: { label: "Overview", icon: "overview" },
  development: { label: "Development", icon: "growth" },
  releases: { label: "Releases", icon: "send" },
  fixes: { label: "Fixes", icon: "edit" },
} as const satisfies Record<ProductTab, object>;

export default function ProductPage({ name, tab }: { name: string; tab: ProductTab }) {
  const used = useProducts();
  const latest = useRuns({ product: name, size: 8 });
  const fixPages = useRunPages({ product: name, kind: "small_fix" });
  const apps = useApps();
  const tickets = useTickets();
  const releases = useReleases();
  if (!used.data) return <Loading error={used.error} />;
  const product = allProducts(used.data, tickets.data ?? [], apps.data ?? []).find((p) => p.name === name);
  if (!product) {
    return (
      <>
        <Band title={apps.data ? "There is no such product" : name} />
        {!apps.data && <Loading error={apps.error} />}
      </>
    );
  }
  const runs = latest.data?.rows ?? [];
  const total = latest.data?.total ?? 0;
  const faults = (tickets.data ?? []).filter((ticket) => ticket.title.startsWith(`${name}, `));
  return (
    <>
      <Tabs label={`Parts of ${name}`} tabs={PRODUCT_TABS.map((one) => ({ key: one, href: productLink(name, one), ...TABS[one] }))} now={tab} />
      <Band title={name} note={product.about} />
      <Body>
        {tab === "overview" && (
          <>
            <Figures
              figures={[
                { label: "Needs you", value: product.needsYou, attention: product.needsYou > 0 },
                { label: "Under way", value: product.open },
                { label: "Finished", value: product.finished },
                { label: "Fixes", value: product.fixes, href: productLink(name, "fixes") },
                { label: "Open faults", value: tickets.data ? product.faults : "Not read", href: productLink(name, "fixes") },
                { label: "Used in all", value: usd(product.spentUsd) },
              ]}
            />
            <div className="grid items-start gap-5 @5xl/main:grid-cols-[minmax(0,1fr)_minmax(0,24rem)]">
              <div className="min-w-0 space-y-5">
                <Card title="Latest requests">
                  {latest.data && total === 0 && <p className="text-mute">None yet.</p>}
                  <ul>
                    {runs.map((run) => (
                      <li key={run.id} className="border-t border-rule py-2.5 first:border-t-0 first:pt-0">
                        <p className="flex items-start justify-between gap-4">
                          <a href={runLink(run.id)} className="name min-w-0">{run.title}</a>
                          <StateMark run={run} />
                        </p>
                        <p className="text-sm text-mute">{[doing(run), `sent ${when(run.started_at)}`].filter(Boolean).join(", ")}</p>
                      </li>
                    ))}
                  </ul>
                  {total > 8 && <p className="mt-2"><a href={productLink(name, "development")} className="link">All {total}, in order</a></p>}
                </Card>
                <Modules app={name} />
              </div>
              <div className="space-y-5">
                <OwnerCard product={name} />
                <Card title="What it runs">
                  <Releases of={releases.data?.find((one) => one.name === name)} />
                  {releases.data && !releases.data.some((one) => one.name === name) && <p className="text-mute">The factory can't release this product yet.</p>}
                  {!releases.data && <p className="text-mute">{releases.error ? "Releases couldn't be read." : "Reading releases…"}</p>}
                  <p className="mt-2"><a href={productLink(name, "releases")} className="link">All releases</a></p>
                  <div className="mt-3"><StarterFixes app={name} /></div>
                </Card>
                <CompareCard app={name} />
              </div>
            </div>
          </>
        )}
        {tab === "development" && <Development product={name} />}
        {tab === "releases" && <ReleaseList product={name} />}
        {tab === "fixes" && (
          <>
            <Card title="Open faults">
              {faults.length === 0 && <p className="text-mute">{tickets.data ? "No open fault." : "Faults not read yet."}</p>}
              <ul>
                {faults.map((ticket) => (
                  <li key={ticket.issue} className="border-t border-rule py-2 first:border-t-0">
                    <a href="#/alerts" className="name">{ticket.title}</a>
                  </li>
                ))}
              </ul>
            </Card>
            <section aria-labelledby="fixes">
              <h2 id="fixes" className="mb-2.5">Fixes asked for</h2>
              <DataTable
                name={`fixes:${name}`}
                {...fixPages}
                columns={RUN_COLUMNS.filter((column) => column.key !== "app" && column.key !== "kind")}
                id={(run) => run.id}
                words={() => ""}
                filters={[STATE_FILTER]}
                start={{ key: "started", down: true }}
                empty="No fix has been asked for."
              />
            </section>
          </>
        )}
      </Body>
    </>
  );
}
