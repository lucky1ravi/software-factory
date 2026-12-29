import type { AppInfo, Summary, Ticket } from "../../api/types";

export interface Product {
  name: string;
  open: number;
  finished: number;
  lastFinished: string | null;
  spentUsd: number;
  /** The run that has waited longest for a person. */
  next: Summary | null;
  faults: number;
}

/** What each app has had, has now, and needs. Runs for a new product have no app yet. */
export function byProduct(runs: Summary[], tickets: Ticket[]): Product[] {
  const found = new Map<string, Summary[]>();
  for (const run of runs) {
    // A change to several apps counts for each of them, with its money shared out.
    for (const name of run.app?.split(" + ") ?? []) {
      found.set(name, [...(found.get(name) ?? []), run]);
    }
  }
  const products = [...found].map(([name, own]) => {
    const ends = own.flatMap((run) => (run.finished_at ? [run.finished_at] : [])).sort();
    const waiting = own.filter((run) => run.needs_you);
    waiting.sort((a, b) => (a.since ?? "").localeCompare(b.since ?? ""));
    return {
      name,
      open: own.filter((run) => run.status !== "done" && run.status !== "stopped").length,
      finished: own.filter((run) => run.status === "done").length,
      lastFinished: ends.at(-1) ?? null,
      spentUsd: own.reduce((sum, run) => sum + run.spent_usd / (run.app?.split(" + ").length ?? 1), 0),
      next: waiting[0] ?? null,
      // A fault's title starts with its app.
      faults: tickets.filter((ticket) => ticket.title.startsWith(`${name}, `)).length,
    };
  });
  // Those that need something come first.
  const needs = (product: Product) => (product.next ? 0 : product.faults ? 1 : 2);
  return products.sort((a, b) => needs(a) - needs(b) || a.name.localeCompare(b.name));
}

export interface ProductRow extends Product {
  about: string;
  needsYou: number;
  /** The newest thing that happened: a request sent or finished. */
  lastActivity: string;
}

/** The apps that a run is about. A change to several apps counts for each. */
export function appsOf(run: Summary): string[] {
  return run.app?.split(" + ") ?? [];
}

/** Every product: those with runs, and the connected apps that have none yet. */
export function allProducts(runs: Summary[], tickets: Ticket[], apps: AppInfo[]): ProductRow[] {
  const used = byProduct(runs, tickets);
  const quiet = apps
    .filter((app) => !used.some((product) => product.name === app.name))
    .map((app) => ({
      name: app.name,
      open: 0,
      finished: 0,
      lastFinished: null,
      spentUsd: 0,
      next: null,
      faults: tickets.filter((ticket) => ticket.title.startsWith(`${app.name}, `)).length,
    }));
  return [...used, ...quiet].map((product) => {
    const own = runs.filter((run) => appsOf(run).includes(product.name));
    const times = own.flatMap((run) => (run.finished_at ? [run.started_at, run.finished_at] : [run.started_at]));
    return {
      ...product,
      about: apps.find((app) => app.name === product.name)?.about ?? "",
      needsYou: own.filter((run) => run.needs_you).length,
      lastActivity: times.sort().at(-1) ?? "",
    };
  });
}
