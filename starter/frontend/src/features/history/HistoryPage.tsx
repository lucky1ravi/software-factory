import { useQuery } from "@tanstack/react-query";
import { get } from "../../api/client";
import type { HistoryLine } from "../../api/types";
import { Problem } from "../../components/Problem";

export function HistoryPage() {
  const history = useQuery({
    queryKey: ["history"],
    queryFn: () => get<HistoryLine[]>("/api/history"),
  });
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">History</h1>
      <Problem error={history.error} onRetry={() => void history.refetch()} />
      <table className="w-full border border-line bg-white text-left">
        <thead>
          <tr className="border-b border-line">
            <th className="p-3">When</th>
            <th className="p-3">Who</th>
            <th className="p-3">What</th>
          </tr>
        </thead>
        <tbody>
          {history.data?.map((line) => (
            <tr key={line.id} className="border-b border-line">
              <td className="p-3">{new Date(line.when).toLocaleString()}</td>
              <td className="p-3">{line.who}</td>
              {/* E-mail addresses are long words: they break instead of widening a phone's screen. */}
              <td className="p-3 [overflow-wrap:anywhere]">
                {line.action}: {line.subject}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
