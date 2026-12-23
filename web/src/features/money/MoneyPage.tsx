import { useFactorySettings, useHome } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import { usd } from "../../format";
import { runLink } from "../../router";

export default function MoneyPage() {
  const home = useHome();
  const settings = useFactorySettings();
  if (!home.data) return <Loading error={home.error} />;
  const { today_usd, day_usd, runs } = home.data;
  const total = runs.reduce((sum, run) => sum + run.spent_usd, 0);
  return (
    <>
      <Band title={`${usd(today_usd)} used today`} note={`The limit is ${usd(day_usd)} a day. All runs together: ${usd(total)}.`}>
        <div role="meter" aria-label="Used of today's limit" aria-valuenow={today_usd} aria-valuemin={0} aria-valuemax={day_usd} className="mt-4 h-2 max-w-xl overflow-hidden rounded-full bg-track">
          <div className="h-full bg-lit" style={{ width: `${Math.min(100, (today_usd / day_usd) * 100)}%` }} />
        </div>
      </Band>
      <Body>
        <p className="text-mute">These are estimates of what the work would cost if paid per use. Work on your Claude plan counts against the plan's limits instead.</p>
        <Card title="Each run">
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="text-mute">
                <tr><th className="py-2 pr-4">Run</th><th className="pr-4">State</th><th className="pr-4 text-right">Used</th><th className="text-right">Limit</th></tr>
              </thead>
              <tbody>
                {runs.map((run) => (
                  <tr key={run.id} className="border-t border-rule">
                    <td className="py-2 pr-4"><a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a></td>
                    <td className="pr-4">{run.headline}</td>
                    <td className="pr-4 text-right tabular-nums">{usd(run.spent_usd)}</td>
                    <td className="text-right tabular-nums">{usd(run.limit_usd)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
        {settings.data && (
          <Card title="Limit for one run">
            <ul>
              {Object.entries(settings.data.runs).map(([size, limit]) => (
                <li key={size}>Size {size}: {usd(limit.usd)} and {limit.hours} hours of agent time</li>
              ))}
            </ul>
          </Card>
        )}
      </Body>
    </>
  );
}
