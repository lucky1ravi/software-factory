import type { Detail } from "../../api/types";
import Card from "../../components/Card";
import { when } from "../../format";

interface Props {
  log: Detail["log"];
}

export default function History({ log }: Props) {
  if (log.length === 0) return null;
  return (
    <Card title="History">
      <ol className="space-y-2 text-sm">
        {[...log].reverse().slice(0, 20).map((entry, index) => (
          <li key={index}>
            {entry.what}
            <span className="block text-mute">{entry.by}, {when(entry.at)}</span>
          </li>
        ))}
      </ol>
    </Card>
  );
}
