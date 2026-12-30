import { get } from "../../api/client";
import { runsUrl, useRuns, type RunsWanted } from "../../api/queries";
import type { RunsPage, Summary } from "../../api/types";
import type { Column, Filter, TableView } from "../../components/DataTable";
import Tag, { type Tone } from "../../components/Tag";
import { usd, when } from "../../format";
import { runLink } from "../../router";

export const KINDS: Record<string, string> = {
  new_product: "New product",
  change: "Change",
  small_fix: "Fix",
  migration: "Migration",
  document: "Document",
  demo: "Demo",
  plan: "Product plan",
  // The factory starts these two by itself.
  operate: "Health check",
  audit: "Audit",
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

/** What a run does or waits for, where that is more than its state. */
export const doing = (run: Summary): string => (run.headline === STATES[stateOfRun(run)] ? "" : run.headline);

export const RUN_COLUMNS: Column<Summary>[] = [
  { key: "issue", title: "No.", number: true, sort: (run) => run.issue ?? 0, show: (run) => run.issue ?? "" },
  {
    key: "title",
    title: "Request",
    main: true,
    sort: (run) => run.title,
    show: (run) => (
      <>
        <a href={runLink(run.id)} className="name">{run.title}</a>
        {doing(run) && <span className="block text-mute">{doing(run)}</span>}
      </>
    ),
  },
  { key: "app", title: "Product", sort: (run) => run.app ?? "", show: (run) => run.app ?? "" },
  { key: "kind", title: "Kind", short: true, sort: kindOf, show: kindOf },
  { key: "state", title: "State", sort: (run) => STATES[stateOfRun(run)], show: (run) => <StateMark run={run} /> },
  { key: "started", title: "Sent", short: true, sort: (run) => run.started_at, show: (run) => when(run.started_at) },
  { key: "finished", title: "Finished", short: true, sort: (run) => run.finished_at ?? "", show: (run) => (run.finished_at ? when(run.finished_at) : "") },
  { key: "spent", title: "Used", number: true, sort: (run) => run.spent_usd, show: (run) => usd(run.spent_usd) },
];

const TONES: Record<State, Tone> = { needs_you: "attn", under_way: "info", done: "ok", stopped: "quiet" };

export function StateMark({ run }: { run: Summary }) {
  const state = stateOfRun(run);
  return <Tag tone={TONES[state]}>{STATES[state]}</Tag>;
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
