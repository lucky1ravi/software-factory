import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { get } from "../../api/client";
import type { HistoryEntry, LatestNews, Me, PageOf, TeamLine } from "../../api/types";
import { Card } from "../../kit/Card";
import type { IconName } from "../../kit/icons";
import { Action, Empty, Head, Icon, Note, Person } from "../../kit/parts";
import { photoAt } from "../../kit/photo";
import { ago } from "../../kit/time";
import { Told, useNews } from "../notifications/news";

/** The page after signing in. The product's own features go here, above what is there now. */
export function HomePage({ me }: { me: Me }) {
  return (
    <>
      <Head title={`Welcome, ${me.name}`} text="What is new for you, and where to go on." />
      <div className="k-grid">
        {me.role === "ADMIN" && <Figures />}
        <NewForYou wide={me.role === "ADMIN" ? 6 : undefined} />
        {me.role === "ADMIN" && <LatestChanges />}
      </div>
    </>
  );
}

/** Each part of the page loads and fails by itself, so that one fault doesn't take the rest. */
function Fault({ error, again }: { error: Error; again: () => void }) {
  return (
    <Note
      tone="bad"
      acts={
        <Action small onClick={again}>
          Try again
        </Action>
      }
    >
      {error.message}
    </Note>
  );
}

const Loading = () => (
  <p role="status" className="k-quiet">
    Loading…
  </p>
);

function Figures() {
  const team = useQuery({
    queryKey: ["team", "figures"],
    queryFn: () => get<PageOf<TeamLine>>("/api/team/page?size=1"),
  });
  const week = useQuery({
    queryKey: ["history", "figures"],
    queryFn: () => get<PageOf<HistoryEntry>>("/api/history/page?size=1&view=changes&since=7"),
  });
  const figures: { title: string; icon: IconName; to: string; from: typeof team | typeof week; value?: number }[] = [
    { title: "People who can sign in", icon: "people", to: "/team?view=active", from: team, value: team.data?.counts.active },
    { title: "Switched off", icon: "block", to: "/team?view=off", from: team, value: team.data?.counts.off },
    { title: "Changes in the last 7 days", icon: "clock", to: "/history?view=changes&since=7", from: week, value: week.data?.found },
  ];
  return figures.map(({ title, icon, to, from, value }) => (
    <section key={title} className="k-card w4" aria-label={title}>
      <dl className="k-stat">
        <dt>
          <Icon name={icon} size={17} />
          {title}
        </dt>
        <dd>
          <b className="k-num">{value?.toLocaleString() ?? (from.error ? "–" : "…")}</b>
          {from.error ? (
            <Action small onClick={() => void from.refetch()}>
              Try again
            </Action>
          ) : (
            <Link className="k-link" to={to} aria-label={`See all: ${title}`}>
              See all
            </Link>
          )}
        </dd>
      </dl>
    </section>
  ));
}

function NewForYou({ wide }: { wide?: 6 }) {
  const news = useQuery({
    queryKey: ["notifications", "latest"],
    queryFn: () => get<LatestNews>("/api/notifications/latest"),
  });
  const { open } = useNews();
  const rows = news.data?.rows.filter((line) => !line.seen).slice(0, 5) ?? [];
  return (
    <Card title="New for you" wide={wide} acts={<Link className="k-link" to="/notifications">See all</Link>}>
      {news.error ? (
        <Fault error={news.error} again={() => void news.refetch()} />
      ) : !news.data ? (
        <Loading />
      ) : rows.length === 0 ? (
        <Empty icon="check" title="You have seen everything" />
      ) : (
        <ul style={{ display: "grid", gap: 6 }}>
          {rows.map((line) => (
            <li key={line.id} className="k-news-row new" style={{ padding: 0 }}>
              <button type="button" onClick={() => open(line)}>
                <Told line={line} />
              </button>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}

function LatestChanges() {
  const latest = useQuery({
    queryKey: ["history", "latest"],
    queryFn: () => get<PageOf<HistoryEntry>>("/api/history/page?size=5&view=changes"),
  });
  return (
    <Card title="Latest changes" wide={6} acts={<Link className="k-link" to="/history">See all</Link>}>
      {latest.error ? (
        <Fault error={latest.error} again={() => void latest.refetch()} />
      ) : !latest.data ? (
        <Loading />
      ) : latest.data.rows.length === 0 ? (
        <Empty icon="clock" title="Nothing yet" text="Every change will be written down here." />
      ) : (
        <div className="k-rows">
          {latest.data.rows.map((line) => (
            <div key={line.id}>
              <div style={{ overflowWrap: "anywhere" }}>
                <Person name={`${line.who} ${line.action}`} line={line.subject} photo={photoAt(line.photo)} />
              </div>
              <small className="k-quiet">{ago(line.when)}</small>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
