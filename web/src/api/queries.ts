import { keepPreviousData, useMutation, useMutationState, useQuery, useQueryClient } from "@tanstack/react-query";

import { get, post } from "./client";
import type {
  AppInfo,
  AppReleases,
  Decision,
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
  RunView,
  Setup,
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
  return useQuery({
    queryKey: ["runs", url],
    queryFn: () => get<RunsPage>(url),
    refetchInterval: 15_000,
    // The last page stays in sight while the next one is read.
    placeholderData: keepPreviousData,
  });
};

export const useProducts = () =>
  useQuery({ queryKey: ["products"], queryFn: () => get<ProductSummary[]>("/api/products"), refetchInterval: 30_000 });

export const useRun = (id: string) =>
  useQuery({
    queryKey: ["run", id],
    queryFn: () => get<RunView>(`/api/runs/${encodeURIComponent(id)}`),
    refetchInterval: 10_000,
  });

/** `seen` is part of the key, so a file is read again when the run has moved on. */
export const useRunFile = (id: string, name: string, seen: string) =>
  useQuery({
    queryKey: ["file", id, name, seen],
    queryFn: () =>
      get<RunFile>(`/api/runs/${encodeURIComponent(id)}/file?name=${encodeURIComponent(name)}`),
  });

export const useApps = () =>
  useQuery({ queryKey: ["apps"], queryFn: () => get<AppInfo[]>("/api/apps"), staleTime: Infinity });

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

export const useDecide = (id: string) =>
  useSend(
    (decision: Decision) => post(`/api/runs/${encodeURIComponent(id)}/decision`, decision),
    ["decide", id],
  );

/** What was sent about this run since it last moved on, from whichever page. */
export const useSent = (id: string, seen: string) =>
  useMutationState({
    filters: { mutationKey: ["decide", id], status: "success" },
    select: (one) => one.state.variables as Decision,
  })
    .filter((one) => one.seen === seen)
    .map((one) => one.command);
