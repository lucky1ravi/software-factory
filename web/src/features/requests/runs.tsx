import { get } from "../../api/client";
import { runsUrl, useRuns, type RunsWanted } from "../../api/queries";
import type { RunsPage, Summary } from "../../api/types";
import type { Column, Filter, TableView } from "../../components/DataTable";
import { usd, when } from "../../format";
import { runLink } from "../../router";

export const KINDS: Record<string, string> = {
  new_product: "New product",
  change: "Change",
  small_fix: "Fix",
  migration: "Migration",
  document: "Document",
  demo: "Demo",
};

export const kindOf = (run: Summary): string => (run.type ? (KINDS[run.type] ?? run.type) : "Not sorted yet");

export type State = "needs_you" | "under_way" | "done" | "stopped";

const STATES: Record<State, string> = {
  needs_you: "Needs you",
  under_way: "Under way",
  done: "Finished",
  stopped: "Stopped",
};

export function stateOfRun(run: Summary): State {
  if (run.needs_you) return "needs_you";
  if (run.status === "done" || run.status === "stopped") return run.status;
  return "under_way";
}

export const RUN_COLUMNS: Column<Summary>[] = [
  { key: "issue", title: "No.", number: true, sort: (run) => run.issue ?? 0, show: (run) => run.issue ?? "" },
  {
    key: "title",
    title: "Request",
    sort: (run) => run.title,
    show: (run) => (
      <>
        <a href={runLink(run.id)} className="font-semibold underline underline-offset-4">{run.title}</a>
        <span className="block text-mute">{run.headline}</span>
      </>
    ),
  },
  { key: "app", title: "Product", sort: (run) => run.app ?? "", show: (run) => run.app ?? "" },
  { key: "kind", title: "Kind", sort: kindOf, show: kindOf },
  { key: "state", title: "State", sort: (run) => STATES[stateOfRun(run)], show: (run) => <StateMark run={run} /> },
  { key: "started", title: "Sent", sort: (run) => run.started_at, show: (run) => when(run.started_at) },
  { key: "finished", title: "Finished", sort: (run) => run.finished_at ?? "", show: (run) => (run.finished_at ? when(run.finished_at) : "") },
  { key: "spent", title: "Used", number: true, sort: (run) => run.spent_usd, show: (run) => usd(run.spent_usd) },
];

function StateMark({ run }: { run: Summary }) {
  const state = stateOfRun(run);
  const look = { needs_you: "bg-attn text-attnink", under_way: "bg-soft", done: "text-ok", stopped: "text-mute" }[state];
  return <span className={`rounded-full px-2 py-0.5 font-semibold whitespace-nowrap ${look}`}>{STATES[state]}</span>;
}

export const STATE_FILTER: Filter<Summary> = {
  key: "state",
  label: "State",
  options: Object.entries(STATES).map(([value, label]) => ({ value, label })),
};

export const KIND_FILTER: Filter<Summary> = {
  key: "kind",
  label: "Kind",
  options: Object.entries(KINDS).map(([value, label]) => ({ value, label })),
};

/** A table of runs that the server searches, sorts and pages. `only` always holds. */
export function useRunPages(only: RunsWanted = {}) {
  const wanted = (view: TableView): RunsWanted => ({
    q: view.words.trim(),
    ...view.chosen,
    sort: view.key,
    down: view.down,
    page: view.page,
    size: view.size,
    ...only,
  });
  return {
    source: function useSource(view: TableView) {
      return useRuns(wanted(view));
    },
    all: async (view: TableView) => (await get<RunsPage>(runsUrl({ ...wanted(view), every: true }))).rows,
  };
}
