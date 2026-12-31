import { useQuery } from "@tanstack/react-query";
import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { get } from "../../api/client";
import type { LatestNews, NewsLine } from "../../api/types";
import { Problem } from "../../components/Problem";
import { Menu } from "../../kit/Menu";
import { Empty, Icon } from "../../kit/parts";
import { Told, useNews } from "./news";

const EVERY_MS = 60_000;

/**
 * Asks for news every minute, but only while somebody uses the page. Otherwise the asking
 * itself would keep a forgotten browser signed in for ever.
 */
function useNewsWhileUsed(ask: () => void) {
  const used = useRef(false);
  const latest = useRef(ask);
  latest.current = ask;
  useEffect(() => {
    const mark = () => {
      used.current = true;
    };
    const events = ["pointerdown", "keydown", "wheel"] as const;
    events.forEach((name) => window.addEventListener(name, mark, { passive: true }));
    const timer = window.setInterval(() => {
      if (used.current && document.visibilityState === "visible") {
        used.current = false;
        latest.current();
      }
    }, EVERY_MS);
    return () => {
      window.clearInterval(timer);
      events.forEach((name) => window.removeEventListener(name, mark));
    };
    // Only once: a new timer for each page that somebody opens would never end.
  }, []);
}

/** The bell at the top: how many are new, and a panel with the newest. */
export function Bell() {
  const news = useQuery({
    queryKey: ["notifications", "latest"],
    queryFn: () => get<LatestNews>("/api/notifications/latest"),
    refetchOnWindowFocus: false,
  });
  useNewsWhileUsed(() => void news.refetch());
  const { open, allSeen, problem, retry } = useNews();
  const fresh = news.data?.fresh ?? 0;
  const rows = news.data?.rows ?? [];
  const group = (title: string, lines: NewsLine[], close: () => void, count?: number) =>
    lines.length > 0 && (
      <div role="group" aria-label={title}>
        <h3>
          {title} {count !== undefined && <i>{count.toLocaleString()}</i>}
        </h3>
        {lines.map((line) => (
          <button
            key={line.id}
            type="button"
            className={`k-one ${line.seen ? "" : "new"}`}
            onClick={() => {
              close();
              open(line);
            }}
          >
            <Told line={line} />
          </button>
        ))}
      </div>
    );
  return (
    <Menu
      label={`Notifications, ${fresh} new`}
      look="k-news"
      onOpen={() => void news.refetch()}
      items={[]}
      body={(close) => (
        <>
          <header>
            <b>Notifications</b>
            {fresh > 0 && (
              <button type="button" onClick={() => allSeen(Math.max(...rows.map((row) => row.id)))}>
                <Icon name="check" size={16} />
                Mark all as read
              </button>
            )}
          </header>
          {(news.error ?? problem) && (
            <div style={{ padding: 12 }}>
              <Problem error={news.error ?? problem} onRetry={() => (news.error ? void news.refetch() : retry())} />
            </div>
          )}
          {news.data && rows.length === 0 && (
            <Empty icon="bell" title="Nothing yet" text="What happens while you are away will be here." />
          )}
          {group("New", rows.filter((row) => !row.seen), close, fresh)}
          {rows.length > 0 && fresh === 0 && (
            <p className="k-calm">
              <Icon name="check" size={18} />
              You have seen everything.
            </p>
          )}
          {group("Earlier", rows.filter((row) => row.seen), close)}
          <footer>
            <Link to="/notifications" onClick={close}>
              See all notifications
              <Icon name="right" size={16} />
            </Link>
          </footer>
        </>
      )}
    >
      <Icon name="bell" size={20} />
      {fresh > 0 && <em>{fresh > 99 ? "99+" : fresh}</em>}
    </Menu>
  );
}
