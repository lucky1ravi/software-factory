import { useApps, useOwnership, useProducts, useTickets } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import DataTable, { type Column, type Filter } from "../../components/DataTable";
import Loading from "../../components/Loading";
import { usd, when } from "../../format";
import { productLink, runLink } from "../../router";
import { allProducts, type ProductRow } from "../today/products";

const COLUMNS: Column<ProductRow>[] = [
  {
    key: "name",
    title: "Product",
    sort: (p) => p.name,
    show: (p) => (
      <>
        <a href={productLink(p.name)} className="font-semibold underline underline-offset-4">{p.name}</a>
        {p.about && <span className="hidden max-w-[60ch] truncate text-mute sm:block">{p.about}</span>}
      </>
    ),
  },
  {
    key: "needs",
    title: "Needs you",
    number: true,
    sort: (p) => p.needsYou,
    show: (p) =>
      p.next ? (
        <a href={runLink(p.next.id)} className="font-semibold text-attn underline underline-offset-4">
          {p.needsYou}<span className="sr-only"> waiting for {p.name}</span>
        </a>
      ) : (
        0
      ),
  },
  { key: "owner", title: "Owner", sort: (p) => p.owner, show: (p) => p.owner },
  { key: "team", title: "Team", sort: (p) => p.team, show: (p) => p.team },
  { key: "open", title: "Under way", number: true, sort: (p) => p.open, show: (p) => p.open },
  { key: "finished", title: "Finished", number: true, sort: (p) => p.finished, show: (p) => p.finished },
  {
    key: "faults",
    title: "Open faults",
    number: true,
    sort: (p) => p.faults,
    show: (p) => <span className={p.faults ? "font-semibold text-warn" : ""}>{p.faults}</span>,
  },
  { key: "last", title: "Last activity", sort: (p) => p.lastActivity, show: (p) => (p.lastActivity ? when(p.lastActivity) : "None yet") },
  { key: "spent", title: "Used", number: true, sort: (p) => p.spentUsd, show: (p) => usd(p.spentUsd) },
];

const SHOW: Filter<ProductRow> = {
  key: "show",
  label: "Show",
  options: [
    { value: "needs", label: "Needs you" },
    { value: "open", label: "Work under way" },
    { value: "faults", label: "With open faults" },
  ],
  match: (p, value) => (value === "needs" ? p.needsYou > 0 : value === "open" ? p.open > 0 : p.faults > 0),
};

export default function ProductsPage() {
  const used = useProducts();
  const apps = useApps();
  const tickets = useTickets();
  const owners = useOwnership();
  if (!used.data) return <Loading error={used.error} />;
  const products = allProducts(used.data, tickets.data ?? [], apps.data ?? [], owners.data);
  const whose: Filter<ProductRow> = {
    key: "whose",
    label: "Whose",
    options: [{ value: "mine", label: "Mine" }],
    match: (p) => p.mine,
  };
  const team: Filter<ProductRow> = {
    key: "team",
    label: "Team",
    options: (owners.data?.teams ?? []).map((one) => ({ value: one.name, label: one.name })),
    match: (p, value) => p.team === value,
  };
  return (
    <>
      <Band title="Products" note="Open a product to see its history, its fixes and what it runs." />
      <Body>
        {(apps.error || tickets.error || owners.error) && <p role="status" className="text-warn">Some of this couldn't be read, so the list may be short of it.</p>}
        <DataTable
          name="products"
          rows={products}
          columns={COLUMNS}
          id={(p) => p.name}
          words={(p) => `${p.name} ${p.about} ${p.owner} ${p.team}`}
          filters={[whose, team, SHOW]}
          start={{ key: "needs", down: true }}
          empty="No products yet."
        />
      </Body>
    </>
  );
}
