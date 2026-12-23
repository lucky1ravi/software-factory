import type { FactorySettings } from "../../api/types";
import { usd } from "../../format";

interface Props {
  agents: FactorySettings["agents"];
}

export default function ScoreCards({ agents }: Props) {
  const worked = agents.flatMap((agent) => (agent.score ? [{ ...agent, score: agent.score }] : []));
  if (!worked.length) return <p className="text-mute">No agent has finished a step yet.</p>;
  return (
    <>
      <p className="mb-3 text-mute">
        From all runs. “Right first time” counts steps whose first try passed the checks. “Same fault again” counts faults seen in more than one run: give those a lesson.
      </p>
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead className="text-mute">
            <tr>
              <th className="py-2 pr-4">Agent</th>
              <th className="pr-4 text-right max-sm:hidden">Steps</th>
              <th className="pr-4 text-right max-sm:hidden">Right first time</th>
              <th className="pr-4 text-right max-sm:hidden">Sent back</th>
              <th className="pr-4 text-right max-sm:hidden">Crashed</th>
              <th className="pr-4 text-right max-sm:hidden">Cost per step</th>
              <th className="text-right max-sm:hidden">Same fault again</th>
            </tr>
          </thead>
          <tbody>
            {worked.map(({ number, title, score }) => (
              <tr key={number} className="border-t border-rule">
                <td className="py-2 pr-4">
                  <span className="font-semibold">{title}</span>
                  <span className="block text-mute sm:hidden">
                    {score.steps} {score.steps === 1 ? "step" : "steps"}, {Math.round((100 * score.first_time) / score.steps)}% right first time, {score.sent_back} sent back, {score.crashed} crashed, {usd(score.usd / score.steps)} a step, same fault again: {score.repeated}
                  </span>
                </td>
                <td className="pr-4 text-right tabular-nums max-sm:hidden">{score.steps}</td>
                <td className="pr-4 text-right tabular-nums max-sm:hidden">{Math.round((100 * score.first_time) / score.steps)}%</td>
                <td className="pr-4 text-right tabular-nums max-sm:hidden">{score.sent_back}</td>
                <td className="pr-4 text-right tabular-nums max-sm:hidden">{score.crashed}</td>
                <td className="pr-4 text-right tabular-nums max-sm:hidden">{usd(score.usd / score.steps)}</td>
                <td className="text-right tabular-nums max-sm:hidden">{score.repeated}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
