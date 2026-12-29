import { useSyncExternalStore } from "react";

export type Route =
  | { page: "today" | "products" | "requests" | "new" | "connect" | "lessons" | "money" | "report" | "alerts" | "factory" | "teams" }
  | { page: "product"; name: string; tab: ProductTab }
  | { page: "settings"; section: string | null }
  | { page: "run"; id: string; file: string | null };

export const PRODUCT_TABS = ["overview", "development", "releases", "fixes"] as const;
export type ProductTab = (typeof PRODUCT_TABS)[number];

const PAGES = ["products", "requests", "new", "connect", "lessons", "money", "report", "alerts", "factory", "teams"] as const;

export function readRoute(hash: string): Route {
  const parts = hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
  const [first, id, word, ...rest] = parts;
  if (first === "run" && id) {
    const name = word === "file" ? rest.join("/") : "";
    return { page: "run", id, file: name || null };
  }
  if (first === "products" && id) {
    return { page: "product", name: id, tab: PRODUCT_TABS.find((tab) => tab === word) ?? "overview" };
  }
  if (first === "settings") return { page: "settings", section: id || null };
  return { page: PAGES.find((page) => page === first) ?? "today" };
}

export function runLink(id: string, file?: string): string {
  const base = `#/run/${encodeURIComponent(id)}`;
  return file ? `${base}/file/${file.split("/").map(encodeURIComponent).join("/")}` : base;
}

export function productLink(name: string, tab: ProductTab = "overview"): string {
  const base = `#/products/${encodeURIComponent(name)}`;
  return tab === "overview" ? base : `${base}/${tab}`;
}

function watch(changed: () => void): () => void {
  window.addEventListener("hashchange", changed);
  return () => window.removeEventListener("hashchange", changed);
}

export function useRoute(): Route {
  return readRoute(useSyncExternalStore(watch, () => window.location.hash));
}
