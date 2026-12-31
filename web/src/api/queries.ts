import { keepPreviousData, useMutation, useMutationState, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useReducer } from "react";

import { get, post } from "./client";
import { replyTo } from "./reply";
import type {
  AppInfo,
  AppReleases,
  CommandName,
  Decision,
  Detail,
  FactorySettings,
  Home,
  KnownMistake,
  Lesson,
  PlannedProduct,
  Ownership,
  ProductSummary,
  ReleaseHistory,
  RunsPage,
  Report,
  RunFile,
  Starter,
  RunView,
  Setup,
  Summary,
  Ticket,
  ConnectOptions,
  Estimate,
  ProviderSettings,
} from "./types";

export const useSetup = () =>
  useQuery({ queryKey: ["setup"], queryFn: () => get<Setup>("/api/setup") });

export const useHome = () =>
  useQuery({ queryKey: ["home"], queryFn: () => get<Home>("/api/home"), refetchInterval: 15_000 });

/** Which runs are wanted: searched, filtered, sorted and one page of them. */
export interface RunsWanted {
  q?: string;
  state?: string;
  kind?: string;
  product?: string;
  whose?: string;
  sort?: string;
  down?: boolean;
  page?: number;
  size?: number;
  /** Every row that matches, and not one page. */
  every?: boolean;
}

export function runsUrl(wanted: RunsWanted): string {
  const asked = Object.entries(wanted).filter(([, value]) => value !== undefined && value !== "");
  return `/api/runs?${new URLSearchParams(asked.map(([key, value]) => [key, String(value)])).toString()}`;
}

export const useRuns = (wanted: RunsWanted) => {
  const url = runsUrl(wanted);
  const now = useNow();
  const { data, error } = useQuery({
    queryKey: ["runs", url],
    queryFn: () => get<RunsPage>(url),
    refetchInterval: 15_000,
    // The last page stays in sight while the next one is read.
    placeholderData: keepPreviousData,
  });
  return { error, data: data && { ...data, rows: data.rows.map(now.ofRun) } };
};

export const useProducts = () =>
  useQuery({ queryKey: ["products"], queryFn: () => get<ProductSummary[]>("/api/products"), refetchInterval: 30_000 });

const runQuery = (id: string) => ({
  queryKey: ["run", id],
  queryFn: () => get<RunView>(`/api/runs/${encodeURIComponent(id)}`),
});

export const useRun = (id: string) => useQuery({ ...runQuery(id), refetchInterval: 10_000 });

/** `seen` is part of the key, so a file is read again when the run has moved on. */
export const useRunFile = (id: string, name: string, seen: string) =>
  useQuery({
    queryKey: ["file", id, name, seen],
    queryFn: () =>
      get<RunFile>(`/api/runs/${encodeURIComponent(id)}/file?name=${encodeURIComponent(name)}`),
  });

export const useApps = () =>
  useQuery({ queryKey: ["apps"], queryFn: () => get<AppInfo[]>("/api/apps"), staleTime: Infinity });

export const useStarters = () =>
  useQuery({ queryKey: ["starters"], queryFn: () => get<Starter[]>("/api/starters"), staleTime: 60_000 });

export const useModules = () =>
  useQuery({ queryKey: ["modules"], queryFn: () => get<PlannedProduct[]>("/api/modules"), refetchInterval: 30_000 });

export const useLessons = () =>
  useQuery({ queryKey: ["lessons"], queryFn: () => get<Lesson[]>("/api/lessons"), refetchInterval: 15_000 });

export const useKnownMistakes = () =>
  useQuery({ queryKey: ["known-mistakes"], queryFn: () => get<KnownMistake[]>("/api/known-mistakes"), staleTime: 30_000 });

export const useFactorySettings = () =>
  useQuery({
    queryKey: ["settings"],
    queryFn: () => get<FactorySettings>("/api/settings"),
    staleTime: Infinity,
  });

/** While a test that was started here runs, GitHub is asked again every few seconds. */
export const useProviders = (asked: { provider: string; at: number } | null = null) =>
  useQuery({
    queryKey: ["providers"],
    queryFn: () => get<ProviderSettings>("/api/providers"),
    refetchInterval: ({ state }) => {
      if (!asked || Date.now() - asked.at > 5 * 60_000) return false;
      const last = state.data?.providers.find((one) => one.id === asked.provider)?.test;
      return last?.conclusion && Date.parse(last.at) >= asked.at - 60_000 ? false : 10_000;
    },
  });

export const useEstimate = () =>
  useQuery({ queryKey: ["estimate"], queryFn: () => get<Estimate[]>("/api/estimate") });

export const useConnectOptions = () =>
  useQuery({ queryKey: ["connect"], queryFn: () => get<ConnectOptions>("/api/connect") });

export const useReports = () =>
  useQuery({ queryKey: ["reports"], queryFn: () => get<Report[]>("/api/reports") });

/** Asked of GitHub for each app, so less often than the runs. */
export const useReleases = () =>
  useQuery({ queryKey: ["releases"], queryFn: () => get<AppReleases[]>("/api/releases"), staleTime: 300_000 });

export const useReleaseHistory = (name: string) =>
  useQuery({
    queryKey: ["releases", name],
    queryFn: () => get<ReleaseHistory>(`/api/releases/${encodeURIComponent(name)}`),
    staleTime: 60_000,
  });

export const useOwnership = () =>
  useQuery({ queryKey: ["ownership"], queryFn: () => get<Ownership>("/api/ownership"), staleTime: 30_000 });

export const useTickets = () =>
  useQuery({ queryKey: ["tickets"], queryFn: () => get<Ticket[]>("/api/tickets") });

/** A change on the server, after which everything on screen is read again. */
export function useSend<TInput, TResult = unknown>(send: (input: TInput) => Promise<TResult>, name?: string[]) {
  const client = useQueryClient();
  return useMutation({ mutationKey: name, mutationFn: send, onSettled: () => client.invalidateQueries() });
}

export const useDecide = ({ id, since }: Summary) =>
  useSend((decision: Decision) => post(`/api/runs/${encodeURIComponent(id)}/decision`, decision), ["decide", id, since ?? ""]);

/** The factory needs about a minute. After this long without a sign of it, the screen no longer counts on it. */
const PATIENCE = 3 * 60_000;
/** The factory saves first and answers then. After this long, both have arrived here. */
const SETTLED = 20_000;
/** The clocks of GitHub and of this device may differ by this much. */
const CLOCKS = 60_000;

/** Draws again at this moment. */
function useAgainAt(moment: number) {
  const [, again] = useReducer((count: number) => count + 1, 0);
  useEffect(() => {
    if (!Number.isFinite(moment)) return;
    const timer = setTimeout(again, Math.max(0, moment - Date.now()) + 50);
    return () => clearTimeout(timer);
  }, [moment]);
}

/** Where a run waited for a person, their decision is on its way now. */
const answered = <T extends { state: string }>(marks: T[]): T[] =>
  marks.map((mark) => (mark.state === "waiting" ? { ...mark, state: "sent" } : mark));

/**
 * A run as it is for this person now. The factory needs about a minute to pick up what
 * they sent. Until then the run says so, and doesn't ask for the same thing again. If the
 * factory answers and the run still waits, it asks again.
 */
export function useNow() {
  const client = useQueryClient();
  const working = useHome().data?.busy ?? [];
  const all = useMutationState({
    filters: { mutationKey: ["decide"], status: "success" },
    select: ({ options, state }) => {
      const [, id = "", since = ""] = options.mutationKey as string[];
      const { command, seen } = state.variables as Decision;
      return { id, since, command, seen, at: state.submittedAt };
    },
  });
  const sent = all
    // A new limit leaves a run where it waits. Everything else moves it on.
    .filter((one) => one.command !== "limit")
    .map((one) => {
      // An approval can be answered before the merge is done, so its work is over only then.
      if (working.includes(Number.parseInt(one.id, 10))) return { ...one, until: Infinity };
      const reply = replyTo(client.getQueryData<RunView>(["run", one.id])?.messages ?? [], one.since);
      const said = reply ? Date.parse(reply.at) : 0;
      // An answer to an earlier try says nothing about this one.
      return { ...one, until: said > one.at - CLOCKS ? said + SETTLED : one.at + PATIENCE };
    })
    .filter((one) => one.until > Date.now());
  useAgainAt(Math.min(...sent.map((one) => one.until)));

  /** What this person sent about a run, as long as the factory still has to deal with it. */
  const sentOf = ({ id, since }: Summary, seen = ""): CommandName | null =>
    sent.filter((one) => one.id === id && (since ? one.since === since : one.seen === seen)).at(-1)?.command ?? null;
  const isSent = (run: Summary) => run.needs_you && sentOf(run) !== null;
  const ofRun = (run: Summary): Summary =>
    isSent(run)
      ? { ...run, needs_you: false, since: null, headline: "Sent. The factory picks it up in about a minute", track: answered(run.track) }
      : run;
  // On its own page, a card says the rest.
  const ofDetail = (detail: Detail): Detail =>
    isSent(detail.summary)
      ? { ...detail, summary: { ...ofRun(detail.summary), headline: "What you sent is on its way to the factory" }, steps: answered(detail.steps) }
      : detail;
  return { sentOf, ofRun, ofDetail };
}

/** All open runs and the last finished ones, as they are for this person now. */
export function useHomeRuns(): Summary[] {
  const now = useNow();
  return (useHome().data?.runs ?? []).map(now.ofRun);
}

/** So many of the runs that wait for this person are read ahead. */
const AHEAD = 5;

/**
 * Reading a run takes a second or two. What waits for this person is what they open next,
 * so it is read before they do. It is read again when it waits for something new.
 */
export function useReadAhead(): void {
  const client = useQueryClient();
  const waiting = useHomeRuns().filter((run) => run.needs_you).slice(0, AHEAD);
  const news = JSON.stringify(waiting.map(({ id, since }) => [id, since]));
  useEffect(() => {
    for (const [id] of JSON.parse(news) as [string, string | null][]) {
      // It is kept for as long as the app is open, because until then it doesn't change.
      void client.prefetchQuery({ ...runQuery(id), gcTime: Infinity });
    }
  }, [client, news]);
}
