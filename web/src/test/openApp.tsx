import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import type { Detail, Home, Message, RunView, Summary } from "../api/types";
import App from "../App";

export const SUMMARY: Summary = {
  id: "0012-x", issue: 12, title: "To-do list", app: "", type: "new_product", status: "waiting",
  waiting: "gate", since: "2026-12-29T10:00:00+00:00", needs_you: true, working_on: "", headline: "Waits for your approval",
  spent_usd: 2, held_usd: 0, limit_usd: 40, steps_done: 1, steps: 2, started_at: "2026-12-29T09:00:00+00:00",
  started_by: "me", track: [],
};

export const DETAIL: Detail = {
  summary: SUMMARY,
  steps: [
    { kind: "agent", label: "Product Analyst", number: 2, task: null, state: "done", tries: 1, usd: 1 },
    { kind: "agent", label: "Spec Critic", number: 3, task: null, state: "done", tries: 1, usd: 1 },
    { kind: "agent", label: "Prototype Builder", number: 4, task: null, state: "done", tries: 1, usd: 1 },
    { kind: "gate", label: "Scope and prototype", number: 1, task: null, state: "waiting", tries: 0, usd: 0 },
    { kind: "agent", label: "Architect", number: 5, task: null, state: "later", tries: 0, usd: 0 },
    { kind: "gate", label: "Design", number: 2, task: null, state: "later", tries: 0, usd: 0 },
  ],
  tasks: [],
  documents: [],
  actions: {
    approve: "gate-1", send_back: "gate-1",
    send_back_to: [{ agent: "product-analyst", label: "Agent 2, Product Analyst" }, { agent: "prototype-builder", label: "Agent 4, Prototype Builder" }],
    answer: false, again: false, advice_needed: false, resume: false, needs_app_name: false, create_app: false, stop: true, limit: true, change: false, documents: false,
  },
  review: { decisions: [], targets: [], faults: [], themes: [] },
  question: "", questions: [], targets: [], assumptions: [], notes: [], open_points: [], left_over: [], pulls: {}, pull: "", part: "",
  app_tests: null, minutes_used: 1, minutes_limit: 360, log: [], seen: "abc", agents: [], feedback: false,
};

export const viewOf = (detail: Detail, messages: Message[] = []): RunView => ({ detail, messages, busy: false, current: true });

const ago = (seconds: number) => new Date(Date.now() - seconds * 1000).toISOString();

/** What a person just sent, and what the factory answered. */
export const talk = (order: string, answer: string): Message[] => [
  { id: 1, by: "sam", factory: false, at: ago(40), body: order },
  { id: 2, by: "github-actions[bot]", factory: true, at: ago(30), body: answer },
];

export const homeOf = (...runs: Summary[]): Home => ({
  me: { login: "sam", approver: true, gates: {} } as unknown as Home["me"],
  runs, counts: { needs_you: runs.length, under_way: 0, done: 0, stopped: 0 }, starting: [], busy: [], damaged: {}, months: [],
  spent_usd: 2, today_usd: 2, day_usd: 150, warn_at: 0.8, stopped_by: null, stopped_why: null,
});

/**
 * The whole app at an address, with its menu and everything around the page.
 * `answers` is what its server says, by address.
 */
export function openApp(hash: string, answers: Record<string, unknown>) {
  const served: Record<string, unknown> = {
    "/api/setup": { ready: true, problem: "", web: false }, "/api/home": homeOf(), "/api/runs": { rows: [], total: 0, page: 1 },
    "/api/ownership": { teams: [], products: {} }, ...answers,
  };
  const fetcher = vi.fn(async (path: string, init?: RequestInit) =>
    new Response(JSON.stringify(init?.method === "POST" ? { sent: "ok" } : (served[path.split("?")[0]!] ?? []))),
  );
  vi.stubGlobal("fetch", fetcher);
  window.location.hash = hash;
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const shown = render(<QueryClientProvider client={client}><App /></QueryClientProvider>);
  return {
    ...shown,
    /** What was asked of the server so far. */
    asked: () => fetcher.mock.calls.map(([path]) => path),
    /** What a person sent last. */
    sent: () => {
      const last = fetcher.mock.calls.filter(([, init]) => init?.method === "POST").at(-1);
      return last && JSON.parse(String(last[1]?.body));
    },
    /** The server has something new, and the open page hears of it. */
    moveOn: async (next: Record<string, unknown>) => {
      Object.assign(served, next);
      await act(() => client.invalidateQueries());
    },
  };
}

export const heading = (name: string | RegExp) => screen.findByRole("heading", { level: 1, name });
export const press = async (name: string | RegExp) => userEvent.click(await screen.findByRole("button", { name }));
/** A link that leads somewhere in the app, such as a step in the list beside the page. */
export const goTo = async (name: string | RegExp) => userEvent.click(await screen.findByRole("link", { name }));
