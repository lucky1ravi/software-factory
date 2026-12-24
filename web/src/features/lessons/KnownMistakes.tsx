import type { KnownMistake } from "../../api/types";
import Card from "../../components/Card";

const readers = (one: KnownMistake) =>
  one.every_agent ? "Every agent" : one.agents.map((agent) => agent.title).join(", ");

export default function KnownMistakes({ mistakes }: { mistakes: KnownMistake[] }) {
  if (mistakes.length === 0) return null;
  return (
    <details>
      <summary className="cursor-pointer py-2 font-semibold">
        Known from the start ({mistakes.length})
      </summary>
      <Card>
        <p>
          Mistakes that others made, or that testing the factory found. Agents read these from
          the first day. They change by pull request.
        </p>
        <ul className="mt-3 space-y-3">
          {mistakes.map((one) => (
            <li key={one.id}>
              <p>
                <strong>{one.id}</strong> {one.rule}
              </p>
              <p className="text-sm opacity-80">
                {readers(one)}. Seen in:{" "}
                {one.url ? (
                  <a href={one.url} target="_blank" rel="noreferrer" className="underline">
                    {one.source}
                  </a>
                ) : (
                  one.source
                )}
              </p>
            </li>
          ))}
        </ul>
      </Card>
    </details>
  );
}
