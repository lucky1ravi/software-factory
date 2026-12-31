import { useQuery } from "@tanstack/react-query";
import { get } from "../../api/client";
import type { LatestNews, NewsLine } from "../../api/types";
import { Problem } from "../../components/Problem";
import { DataTable } from "../../kit/DataTable";
import { Action, Head } from "../../kit/parts";
import { Told, useNews } from "./news";

export function NotificationsPage() {
  const { open, allSeen, problem, retry } = useNews();
  const latest = useQuery({
    queryKey: ["notifications", "latest"],
    queryFn: () => get<LatestNews>("/api/notifications/latest"),
  });
  const { fresh = 0, rows = [] } = latest.data ?? {};
  return (
    <>
      <Head title="Notifications" text="What happened while you were away. Only you see these.">
        <Action
          icon="check"
          disabled={fresh === 0}
          onClick={() => allSeen(Math.max(...rows.map((row) => row.id)))}
        >
          Mark all as read
        </Action>
      </Head>
      <Problem error={problem} onRetry={retry} />
      <DataTable<NewsLine>
        label="Notifications"
        queryKey="notifications"
        path="/api/notifications/page"
        plain
        columns={[
          {
            title: "Notification",
            show: (line) => (
              <div className={`k-news-row ${line.seen ? "" : "new"}`} style={{ padding: 0 }}>
                <button type="button" onClick={() => open(line)}>
                  <Told line={line} />
                </button>
              </div>
            ),
          },
        ]}
        views={[
          { title: "All", value: "all" },
          { title: "New", value: "new", tone: "main" },
          { title: "Earlier", value: "earlier" },
        ]}
        find="Search notifications"
        sort={{ by: "NEW" }}
        name={(line) => line.title}
        empty={{ icon: "bell", title: "Nothing yet", text: "What happens while you are away will be here." }}
      />
    </>
  );
}
