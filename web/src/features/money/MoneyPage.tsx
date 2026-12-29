import { useFactorySettings, useHome, useProducts } from "../../api/queries";
import type { Summary } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import DataTable, { type Column } from "../../components/DataTable";
import Loading from "../../components/Loading";
import { usd } from "../../format";
import { runLink } from "../../router";
import { useRunPages } from "../requests/runs";

/** "2026-12" as "December 2026". */
function monthName(month: string): string {
  const [year = 0, number = 1] = month.split("-").map(Number);
  return new Date(year, number - 1).toLocaleDateString("en-GB", { month: "long", year: "numeric" });
}

const COLUMNS: Column<Summary>[] = [
  {
    key: "title",
    title: "Run",
    sort: (run) => run.title,
    show: (run) => <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a>,
  },
  { key: "state", title: "State", sort: (run) => run.headline, show: (run) => run.headline },
  { key: "spent", title: "Used", number: true, sort: (run) => run.spent_usd, show: (run) => usd(run.spent_usd) },
  { key: "limit", title: "Limit", number: true, text: (run) => run.limit_usd, show: (run) => usd(run.limit_usd) },
];

export default function MoneyPage() {
  const home = useHome();
  const settings = useFactorySettings();
  const used = useProducts();
  const pages = useRunPages();
  if (!home.data) return <Loading error={home.error} />;
  const { today_usd, day_usd, runs } = home.data;
  const total = home.data.spent_usd;
  const { warn_at, months } = home.data;
  const nearDay = today_usd >= warn_at * day_usd;
  const nearOwn = runs.filter(
    (run) => run.status !== "done" && run.status !== "stopped" && run.spent_usd >= warn_at * run.limit_usd,
  );
  const products = [...(used.data ?? [])].sort((a, b) => b.spentUsd - a.spentUsd);
  const unnamed = used.data ? total - products.reduce((sum, product) => sum + product.spentUsd, 0) : 0;
  return (
    <>
      <Band title={`${usd(today_usd)} used today`} note={`The limit is ${usd(day_usd)} a day. All runs together: ${usd(total)}.`}>
        <div role="meter" aria-label="Used of today's limit" aria-valuenow={today_usd} aria-valuemin={0} aria-valuemax={day_usd} className="mt-4 h-2 max-w-xl overflow-hidden rounded-full bg-rule">
          <div className="h-full bg-primary" style={{ width: `${Math.min(100, (today_usd / day_usd) * 100)}%` }} />
        </div>
      </Band>
      <Body>
        {(nearDay || nearOwn.length > 0) && (
          <div role="alert" className="rounded-xl border border-l-4 border-rule border-l-attn bg-sheet p-4 sm:px-5">
            {nearDay && <p className="font-semibold">Today's work is close to the daily limit of {usd(day_usd)}. New steps wait once it is used.</p>}
            {nearOwn.map((run) => (
              <p key={run.id}>
                <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a> has used {usd(run.spent_usd)} of its {usd(run.limit_usd)}.
              </p>
            ))}
          </div>
        )}
        <p className="text-mute">These are estimates of what the work would cost if paid per use. Work on your Claude plan counts against the plan's limits instead.</p>
        <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,28rem)]">
        <div className="min-w-0 space-y-5 xl:order-2">
        {products.length > 0 && (
          <Card title="By product">
            <ul>
              {products.map((product) => (
                <li key={product.name} className="flex justify-between gap-4 border-t border-rule py-2 first:border-t-0">
                  <span className="min-w-0 break-words">{product.name}</span>
                  <span className="shrink-0 tabular-nums">{usd(product.spentUsd)}</span>
                </li>
              ))}
              {unnamed > 0.005 && (
                <li className="flex justify-between gap-4 border-t border-rule py-2 text-mute">
                  <span>Work with no app yet</span>
                  <span className="shrink-0 tabular-nums">{usd(unnamed)}</span>
                </li>
              )}
            </ul>
          </Card>
        )}
        {months.length > 0 && (
          <Card title="By month">
            <ul>
              {months.map(({ month, usd: used }) => (
                <li key={month} className="flex justify-between gap-4 border-t border-rule py-2 first:border-t-0">
                  <span>{monthName(month)}</span>
                  <span className="tabular-nums">{usd(used)}</span>
                </li>
              ))}
            </ul>
          </Card>
        )}
        {settings.data && (
          <Card title="Limit for one run">
            <ul>
              {Object.entries(settings.data.runs).map(([size, limit]) => (
                <li key={size}>Size {size}: {usd(limit.usd)} and {limit.hours} {limit.hours === 1 ? "hour" : "hours"} of agent time</li>
              ))}
            </ul>
          </Card>
        )}
        </div>
        <div className="min-w-0 xl:order-1">
        <h2>Each run</h2>
        <DataTable
          name="money"
          {...pages}
          columns={COLUMNS}
          id={(run) => run.id}
          words={() => ""}
          start={{ key: "started", down: true }}
          empty="No runs yet."
        />
        </div>
        </div>
      </Body>
    </>
  );
}
