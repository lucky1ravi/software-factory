import { useApps, useProducts, useReleases, useRuns, useTickets } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import DataTable from "../../components/DataTable";
import Figures from "../../components/Figures";
import Loading from "../../components/Loading";
import { usd, when } from "../../format";
import { productLink, PRODUCT_TABS, runLink, type ProductTab } from "../../router";
import { RUN_COLUMNS, STATE_FILTER, useRunPages } from "../requests/runs";
import Modules from "../today/Modules";
import { allProducts } from "../today/products";
import Releases from "../today/Releases";
import StarterFixes from "../today/StarterFixes";
import Development from "./Development";
import OwnerCard from "./OwnerCard";
import ReleaseList from "./ReleaseList";

const TABS: Record<ProductTab, string> = { overview: "Overview", development: "Development", releases: "Releases", fixes: "Fixes" };

export default function ProductPage({ name, tab }: { name: string; tab: ProductTab }) {
  const used = useProducts();
  const latest = useRuns({ product: name, size: 8 });
  const fixPages = useRunPages({ product: name, kind: "small_fix" });
  const apps = useApps();
  const tickets = useTickets();
  const releases = useReleases();
  if (!used.data) return <Loading error={used.error} />;
  const product = allProducts(used.data, tickets.data ?? [], apps.data ?? []).find((p) => p.name === name);
  const above = (
    <p className="text-sm">
      <a href="#/products" className="underline underline-offset-4">Products</a> / {name}
    </p>
  );
  if (!product) {
    return (
      <>
        <Band title={apps.data ? "There is no such product" : name} above={above} />
        {!apps.data && <Loading error={apps.error} />}
      </>
    );
  }
  const runs = latest.data?.rows ?? [];
  const total = latest.data?.total ?? 0;
  const faults = (tickets.data ?? []).filter((ticket) => ticket.title.startsWith(`${name}, `));
  return (
    <>
      <Band title={name} note={product.about} above={above}>
        <nav aria-label={`Parts of ${name}`} className="mt-3 -mb-4 flex flex-wrap gap-1">
          {PRODUCT_TABS.map((one) => (
            <a
              key={one}
              href={productLink(name, one)}
              aria-current={tab === one ? "page" : undefined}
              className="border-b-2 border-transparent px-3 py-2 font-semibold text-mute hover:text-ink aria-[current=page]:border-primary aria-[current=page]:text-ink"
            >
              {TABS[one]}
            </a>
          ))}
        </nav>
      </Band>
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
            <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,28rem)]">
              <div className="min-w-0 space-y-5">
                <Card title="Latest requests">
                  {latest.data && total === 0 && <p className="text-mute">None yet.</p>}
                  <ul>
                    {runs.map((run) => (
                      <li key={run.id} className="flex justify-between gap-4 border-t border-rule py-2 first:border-t-0">
                        <span className="min-w-0">
                          <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a>
                          <span className="block text-sm text-mute">{run.headline}</span>
                        </span>
                        <span className="shrink-0 text-sm text-mute">{when(run.started_at)}</span>
                      </li>
                    ))}
                  </ul>
                  {total > 8 && <p className="mt-2"><a href={productLink(name, "development")} className="font-semibold underline underline-offset-4">All {total}, in order</a></p>}
                </Card>
                <Modules app={name} />
              </div>
              <div className="space-y-5">
                <OwnerCard product={name} />
                <Card title="What it runs">
                  <Releases of={releases.data?.find((one) => one.name === name)} />
                  {releases.data && !releases.data.some((one) => one.name === name) && <p className="text-mute">The factory can't release this product yet.</p>}
                  {!releases.data && <p className="text-mute">{releases.error ? "Releases couldn't be read." : "Reading releases…"}</p>}
                  <p className="mt-2"><a href={productLink(name, "releases")} className="font-semibold underline underline-offset-4">All releases</a></p>
                  <div className="mt-3"><StarterFixes app={name} /></div>
                </Card>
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
                    <a href="#/alerts" className="font-semibold underline underline-offset-4">{ticket.title}</a>
                  </li>
                ))}
              </ul>
            </Card>
            <h2>Fixes asked for</h2>
            <DataTable
              name={`fixes:${name}`}
              source={fixPages}
              columns={RUN_COLUMNS.filter((column) => column.key !== "app" && column.key !== "kind")}
              id={(run) => run.id}
              words={() => ""}
              filters={[STATE_FILTER]}
              start={{ key: "started", down: true }}
              empty="No fix has been asked for."
            />
          </>
        )}
      </Body>
    </>
  );
}
