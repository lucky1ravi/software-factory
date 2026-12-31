import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { post } from "../../api/client";
import type { NewsLine } from "../../api/types";
import type { IconName } from "../../kit/icons";
import { Icon } from "../../kit/parts";
import { ago, moment } from "../../kit/time";

/** The picture of each kind that the server sends. An unknown kind gets the bell. */
const PICTURES: Record<string, IconName> = { team: "people", account: "person" };

/** One notification, as in the bell's panel and on the page. */
export function Told({ line }: { line: NewsLine }) {
  return (
    <>
      <span className="k-pic">
        <Icon name={PICTURES[line.kind] ?? "bell"} size={18} />
      </span>
      <span className="k-told">
        <b>{line.title}</b>
        {line.body && <span>{line.body}</span>}
        <small title={moment(line.when)}>{ago(line.when)}</small>
      </span>
      {!line.seen && (
        <em>
          <span className="k-hide">New</span>
        </em>
      )}
    </>
  );
}

/** What can be done with notifications, the same in the panel and on the page. */
export function useNews() {
  const queries = useQueryClient();
  const go = useNavigate();
  const again = () => queries.invalidateQueries({ queryKey: ["notifications"] });
  const one = useMutation({ mutationFn: (id: number) => post(`/api/notifications/${id}/seen`), onSettled: again });
  const all = useMutation({
    mutationFn: (upTo: number) => post("/api/notifications/seen", { upTo }),
    onSettled: again,
  });
  return {
    /** Opens what it's about, and it isn't new any more. */
    open: (line: NewsLine) => {
      if (!line.seen) {
        one.mutate(line.id);
      }
      // Only addresses inside the app.
      if (/^\/(?!\/)/.test(line.link)) {
        void go(line.link);
      }
    },
    allSeen: (upTo: number) => all.mutate(upTo),
    problem: all.error ?? one.error,
    /** Tries again what the problem is about. */
    retry: () => {
      if (all.isError) {
        all.mutate(all.variables);
      } else if (one.isError) {
        one.mutate(one.variables);
      }
    },
  };
}
