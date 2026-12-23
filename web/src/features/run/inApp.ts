import type { RunDocument } from "../../api/types";
import { runLink } from "../../router";

/** The factory's messages link to files on GitHub. Open this run's files here instead. */
export function inApp(id: string, documents: RunDocument[]) {
  return (href: string): string | null => {
    const marker = `/.factory/runs/${id}/`;
    const at = href.indexOf(marker);
    if (at < 0) return null;
    const name = decodeURIComponent(href.slice(at + marker.length).split(/[?#]/)[0] ?? "");
    return documents.some((doc) => doc.name === name) ? runLink(id, name) : null;
  };
}
