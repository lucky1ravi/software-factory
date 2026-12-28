import { useSyncExternalStore } from "react";

export type Route =
  | { page: "today" | "new" | "connect" | "lessons" | "money" | "report" | "alerts" | "factory" }
  | { page: "settings"; section: string | null }
  | { page: "run"; id: string; file: string | null };

const PAGES = ["new", "connect", "lessons", "money", "report", "alerts", "factory"] as const;

export function readRoute(hash: string): Route {
  const parts = hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
  const [first, id, word, ...rest] = parts;
  if (first === "run" && id) {
    const name = word === "file" ? rest.join("/") : "";
    return { page: "run", id, file: name || null };
  }
  if (first === "settings") return { page: "settings", section: id || null };
  return { page: PAGES.find((page) => page === first) ?? "today" };
}

export function runLink(id: string, file?: string): string {
  const base = `#/run/${encodeURIComponent(id)}`;
  return file ? `${base}/file/${file.split("/").map(encodeURIComponent).join("/")}` : base;
}

function watch(changed: () => void): () => void {
  window.addEventListener("hashchange", changed);
  return () => window.removeEventListener("hashchange", changed);
}

export function useRoute(): Route {
  return readRoute(useSyncExternalStore(watch, () => window.location.hash));
}
