import { useEstimate } from "../../api/queries";
import type { Estimate as Row } from "../../api/types";
import Card from "../../components/Card";
import { usd } from "../../format";

const NAMES: Record<string, string> = { S: "Small", M: "Medium", L: "Large" };

const span = (hours: number) => (hours < 48 ? `${hours} hours` : `${Math.round(hours / 24)} days`);

function Size({ row }: { row: Row }) {
  const { past } = row;
  return (
    <li>
      <strong>{NAMES[row.size] ?? row.size}.</strong>{" "}
      {past ? (
        <>
          Usually {usd(past.usd)} ({usd(past.usd_low)} to {usd(past.usd_high)}), {past.agent_minutes} minutes of agent
          work, and {span(past.hours)} from request to finish, waiting for you included. From {row.runs} finished runs.
        </>
      ) : (
        <>
          Not enough finished runs to say yet ({row.runs} so far).
        </>
      )}{" "}
      <span className="text-mute">
        It stops at {usd(row.limit_usd)} or {row.limit_hours} agent hours.
      </span>
    </li>
  );
}

export default function Estimate() {
  const rows = useEstimate().data;
  if (!rows) return null;
  return (
    <Card title="What it may cost and take">
      <p className="max-w-2xl">
        The factory sets the size after it reads your request. These are its own finished runs, not a promise.
      </p>
      <ul className="mt-3 max-w-2xl space-y-2">
        {rows.map((row) => (
          <Size key={row.size} row={row} />
        ))}
      </ul>
    </Card>
  );
}
