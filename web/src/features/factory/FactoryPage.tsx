import { useFactorySettings } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import ScoreCards from "./ScoreCards";
import { modelName, usd } from "../../format";

export default function FactoryPage() {
  const settings = useFactorySettings();
  if (!settings.data) return <Loading error={settings.error} />;
  const { agents, gates, approvers, backup, version } = settings.data;
  return (
    <>
      <Band title="Agents and gates" note="Read only. Changing them is a change to the factory's code, which you review like any other." />
      <Body>
        <div className="grid items-start gap-5 2xl:grid-cols-2">
        <Card title="Agents">
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="text-mute">
                <tr><th className="py-2 pr-4">No.</th><th className="pr-4">Agent</th><th className="pr-4 max-sm:hidden">Model</th><th className="text-right sm:pr-4">Most per try</th><th className="text-right max-sm:hidden">Time</th></tr>
              </thead>
              <tbody>
                {agents.map((agent) => (
                  <tr key={agent.number} className="border-t border-rule">
                    <td className="py-2 pr-4 tabular-nums">{agent.number}</td>
                    <td className="pr-4">
                      <span className="font-semibold">{agent.title}</span>
                      <span className="block text-mute sm:hidden">{modelName(agent.model)}, up to {agent.minutes} min</span>
                    </td>
                    <td className="whitespace-nowrap pr-4 max-sm:hidden">{modelName(agent.model)}</td>
                    <td className="text-right tabular-nums sm:pr-4">{usd(agent.usd)}</td>
                    <td className="whitespace-nowrap text-right tabular-nums max-sm:hidden">{agent.minutes} min</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
        <Card title="How the agents do">
          <ScoreCards agents={agents} />
        </Card>
        </div>
        <Card title="Gates">
          <ul>
            {gates.map((gate) => <li key={gate.name}>Gate {gate.name.replace("gate-", "")}: {gate.title}</li>)}
          </ul>
          <p className="mt-3 text-mute">
            Can approve: {approvers.join(", ") || "nobody"}. Backup: {backup.join(", ") || "nobody yet"}.
          </p>
        </Card>
        <p className="text-mute">Version of this app: {version}</p>
      </Body>
    </>
  );
}
