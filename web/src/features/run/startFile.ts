import type { RunDocument } from "../../api/types";

/** What to open first: the newest thing that waits to be looked at, or the request. */
export function startFile(documents: RunDocument[]): string | null {
  const readable = documents.filter((doc) => doc.group === "Documents");
  const fresh = readable.filter((doc) => doc.new && doc.name.endsWith(".md"));
  return (fresh.at(-1) ?? readable[0])?.name ?? null;
}
