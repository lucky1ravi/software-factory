import type { HistoryEntry } from "../../api/types";
import { DataTable } from "../../kit/DataTable";
import { Head, Person } from "../../kit/parts";
import { photoAt } from "../../kit/photo";
import { ago, moment } from "../../kit/time";

export function HistoryPage() {
  return (
    <>
      <Head title="History" text="Who did what, and when. Nobody can change or delete these lines." />
      <DataTable<HistoryEntry>
        label="History"
        queryKey="history"
        path="/api/history/page"
        columns={[
          { title: "Who", sort: "WHO", show: (line) => <Person name={line.who} photo={photoAt(line.photo)} /> },
          {
            title: "What",
            whole: true,
            show: (line) => (
              // Email addresses are long words: they break instead of widening a phone's screen.
              <span style={{ overflowWrap: "anywhere" }}>
                <b style={{ fontWeight: 600 }}>{line.action[0]?.toLocaleUpperCase() + line.action.slice(1)}</b>
                <br />
                <span className="k-quiet">{line.subject}</span>
              </span>
            ),
          },
          {
            title: "When",
            whole: true,
            sort: "WHEN",
            show: (line) => (
              <span style={{ whiteSpace: "nowrap" }}>
                {moment(line.when)}
                <br />
                <small className="k-quiet">{ago(line.when)}</small>
              </span>
            ),
          },
        ]}
        views={[
          { title: "All", value: "all" },
          { title: "Changes", value: "changes" },
          { title: "Sign-ins", value: "sign-ins" },
        ]}
        filters={[
          {
            title: "When",
            name: "since",
            single: true,
            options: [
              ["1", "Last 24 hours"],
              ["7", "Last 7 days"],
              ["30", "Last 30 days"],
              ["365", "Last year"],
            ],
          },
        ]}
        find="Search by person or by what was done"
        sort={{ by: "WHEN", down: true }}
        name={(line) => line.action}
        empty={{ icon: "clock", title: "Nothing yet", text: "Every change will be written down here." }}
      />
    </>
  );
}
