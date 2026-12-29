import type { AppInfo, ProductSummary, Ticket } from "../../api/types";

export interface ProductRow extends ProductSummary {
  about: string;
  faults: number;
}

/** Every product: those with runs, and the connected apps that have none yet. */
export function allProducts(used: ProductSummary[], tickets: Ticket[], apps: AppInfo[]): ProductRow[] {
  const quiet = apps
    .filter((app) => !used.some((product) => product.name === app.name))
    .map((app) => ({ name: app.name, open: 0, finished: 0, needsYou: 0, fixes: 0, next: null, lastActivity: "", spentUsd: 0 }));
  const rows = [...used, ...quiet].map((product) => ({
    ...product,
    about: apps.find((app) => app.name === product.name)?.about ?? "",
    // A fault's title starts with its app.
    faults: tickets.filter((ticket) => ticket.title.startsWith(`${product.name}, `)).length,
  }));
  // Those that need something come first.
  const needs = (product: ProductRow) => (product.next ? 0 : product.faults ? 1 : 2);
  return rows.sort((a, b) => needs(a) - needs(b) || a.name.localeCompare(b.name));
}
