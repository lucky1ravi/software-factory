import { useSyncExternalStore } from "react";
import { flushSync } from "react-dom";

import { calm } from "./components/motion";

export type Route =
  | { page: "today" | "products" | "requests" | "connect" | "lessons" | "money" | "report" | "alerts" | "factory" | "teams" }
  | { page: "product"; name: string; tab: ProductTab }
  | { page: "settings"; section: string | null }
  /** `kind` is the starter that was picked before, on the page about them. */
  | { page: "new"; kind: string | null }
  | { page: "starters"; starter: string | null }
  | RunRoute;

/** The parts of one request. */
export type RunRoute =
  | { page: "run"; id: string }
  | { page: "documents"; id: string; file: string | null }
  | { page: "questions" | "review"; id: string; step: number | null };

export const PRODUCT_TABS = ["overview", "development", "releases", "fixes"] as const;
export type ProductTab = (typeof PRODUCT_TABS)[number];

const PAGES = ["products", "requests", "connect", "lessons", "money", "report", "alerts", "factory", "teams"] as const;

export function readRoute(hash: string): Route {
  const parts = hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
  const [first, id, word, ...rest] = parts;
  if (first === "run" && id) {
    if (word === "review" || word === "questions") {
      return { page: word, id, step: /^\d+$/.test(rest[0] ?? "") ? Number(rest[0]) : null };
    }
    if (word === "file" || word === "documents") return { page: "documents", id, file: (word === "file" && rest.join("/")) || null };
    return { page: "run", id };
  }
  if (first === "products" && id) {
    return { page: "product", name: id, tab: PRODUCT_TABS.find((tab) => tab === word) ?? "overview" };
  }
  if (first === "settings") return { page: "settings", section: id || null };
  if (first === "new") return { page: "new", kind: id || null };
  if (first === "starters") return { page: "starters", starter: id || null };
  return { page: PAGES.find((page) => page === first) ?? "today" };
}

export const isRun = (route: Route): route is RunRoute => "id" in route;

/** A request, or one of its documents. */
export function runLink(id: string, file?: string): string {
  const base = `#/run/${encodeURIComponent(id)}`;
  return file ? `${base}/file/${file.split("/").map(encodeURIComponent).join("/")}` : base;
}

export const documentsLink = (id: string) => `${runLink(id)}/documents`;

const step = (at?: number) => (at === undefined ? "" : `/${at}`);

/** Everything to look at before a gate. Without a step, it goes on where the person stopped. */
export const reviewLink = (id: string, at?: number) => `${runLink(id)}/review${step(at)}`;

/** What an agent wants to know, one question at a time. */
export const questionsLink = (id: string, at?: number) => `${runLink(id)}/questions${step(at)}`;

/** Where a person does what a run waits for. */
export function nextLink(run: { id: string; waiting: string | null }): string {
  if (run.waiting === "gate") return reviewLink(run.id);
  return run.waiting === "answer" ? questionsLink(run.id) : runLink(run.id);
}

export function productLink(name: string, tab: ProductTab = "overview"): string {
  const base = `#/products/${encodeURIComponent(name)}`;
  return tab === "overview" ? base : `${base}/${tab}`;
}

/** Which page an address is on. The steps of a review are one page, and so are the documents. */
function pageOf(hash: string): string {
  const route = readRoute(hash);
  return [route.page, "id" in route && route.id, "name" in route && `${route.name}/${route.tab}`].filter(Boolean).join("/");
}

const listeners = new Set<() => void>();
let shown = "";
let back = false;

function moved(): void {
  const from = pageOf(shown);
  shown = window.location.hash;
  const draw = () => flushSync(() => listeners.forEach((listener) => listener()));
  if (pageOf(shown) === from) return draw();
  const turn = () => {
    draw();
    // A new page starts at its top. On the way back, the browser finds the old place itself.
    if (!back) document.documentElement.scrollTop = 0;
  };
  if (document.startViewTransition && !calm()) document.startViewTransition(turn);
  else turn();
}

function watch(changed: () => void): () => void {
  if (listeners.size === 0) {
    shown = window.location.hash;
    window.addEventListener("hashchange", moved);
    (window as { navigation?: EventTarget }).navigation?.addEventListener("navigate", noteWay);
  }
  listeners.add(changed);
  return () => {
    listeners.delete(changed);
    if (listeners.size > 0) return;
    window.removeEventListener("hashchange", moved);
    (window as { navigation?: EventTarget }).navigation?.removeEventListener("navigate", noteWay);
  };
}

function noteWay(event: Event): void {
  back = (event as Event & { navigationType?: string }).navigationType === "traverse";
}

export function useRoute(): Route {
  return readRoute(useSyncExternalStore(watch, () => window.location.hash));
}
