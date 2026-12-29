import type { RunDocument } from "../../api/types";

const PICTURES = "prototype/pictures/";

export function isPicture(doc: RunDocument): boolean {
  return doc.name.startsWith(PICTURES);
}

export function isPrototype(doc: RunDocument): boolean {
  return doc.name.startsWith("prototype/") && doc.name.endsWith(".html");
}

/** The prototype that waits for this decision. One that was approved earlier isn't it. */
export function newPrototype(documents: RunDocument[]): RunDocument | undefined {
  return documents.find((doc) => doc.new && isPrototype(doc));
}

/** The prototype by itself, for its own tab. The server shuts it off from the app. */
export function openAddress(id: string, name: string, seen: string): string {
  return `/preview/${encodeURIComponent(id)}?name=${encodeURIComponent(name)}&v=${seen}`;
}

/** One screen of the prototype. Without a name, it opens the first one. */
export function screenAddress(address: string, screen?: string): string {
  return screen ? `${address}#${encodeURIComponent(screen)}` : address;
}

export function downloadAddress(id: string, name: string): string {
  return `/api/runs/${encodeURIComponent(id)}/prototype?name=${encodeURIComponent(name)}`;
}

/** Screen pictures by the screen they were taken on: overview, phone, laptop. */
export function byScreen(pictures: RunDocument[]): [string, RunDocument[]][] {
  const groups = new Map<string, RunDocument[]>();
  for (const picture of pictures) {
    const screen = picture.title.split(/[ :]/)[0] ?? picture.title;
    groups.set(screen, [...(groups.get(screen) ?? []), picture]);
  }
  return [...groups];
}
