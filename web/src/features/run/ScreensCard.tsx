import { useState } from "react";

import { useRunFile } from "../../api/queries";
import type { RunDocument } from "../../api/types";

interface Props {
  id: string;
  documents: RunDocument[];
  /** The folder of the app in hand. Empty for a run with one app. */
  part: string;
  /** What the request is about. The screen that it names is shown first. */
  title: string;
  seen: string;
}

// The first page is "desktop.png" and "phone.png". Another screen has its name in front.
const PICTURE = /screens\/(?:([a-z0-9-]+)-)?(desktop|phone)\.png$/;

/** The pictures of each screen together, the first page first, a computer before a phone. */
function byScreen(pictures: RunDocument[]): [string, RunDocument[]][] {
  const screens = new Map<string, RunDocument[]>();
  for (const picture of [...pictures].sort((a, b) => a.name.localeCompare(b.name, "en"))) {
    const name = picture.name.match(PICTURE)?.[1] ?? "";
    screens.set(name, [...(screens.get(name) ?? []), picture]);
  }
  return [...screens].sort(([a], [b]) => a.localeCompare(b, "en"));
}

/** The name of a file has no apostrophe: "today-s-rooms" means "Today's rooms". */
function heading(name: string): string {
  const words = name.replace(/-s(?=-|$)/g, "'s").replaceAll("-", " ");
  return words ? words.charAt(0).toUpperCase() + words.slice(1) : "First page";
}

/** A picture of the built app. All of them are looked at together. */
export const isScreen = (doc: RunDocument) => PICTURE.test(doc.name);

/** The screen that shares the most words with the title, or else the first one. */
function fitting(screens: [string, RunDocument[]][], title: string): string {
  const words: string[] = title.toLowerCase().match(/[a-z]{4,}/g) ?? [];
  const shared = (name: string) => name.split("-").filter((word) => words.includes(word)).length;
  return screens.map(([name]) => name).reduce((best, name) => (shared(name) > shared(best) ? name : best));
}

/** The newest pictures of this app's built screens: those of the last task that has any. */
export function newestScreens(documents: RunDocument[], part = ""): RunDocument[] {
  const pictures = documents.filter((doc) => PICTURE.test(doc.name) && doc.name.startsWith(part && `${part}/`));
  const place = (name: string) => name.replace(PICTURE, "");
  const places = pictures.map((doc) => place(doc.name));
  places.sort((a, b) => a.localeCompare(b, "en", { numeric: true }));
  return pictures.filter((doc) => place(doc.name) === places.at(-1));
}

function Picture({ id, picture, screen, seen }: { id: string; picture: RunDocument; screen: string; seen: string }) {
  const file = useRunFile(id, picture.name, seen);
  const phone = picture.name.endsWith("phone.png");
  const title = phone ? "On a phone" : "On a computer";
  return (
    <figure className={phone ? "w-40 shrink-0" : "min-w-0 flex-1 basis-80"}>
      <figcaption className="mb-1 font-semibold text-mute">{title}</figcaption>
      <div tabIndex={0} role="region" aria-label={`${screen}, ${title.toLowerCase()}`} className="max-h-96 overflow-auto rounded-md border border-rule">
        {file.data ? (
          <img src={file.data.content} alt={`${screen}, ${title.toLowerCase()}`} className="w-full" />
        ) : (
          <p role="status" className="p-3 text-mute">{file.error ? "This picture can't be opened." : "Opening…"}</p>
        )}
      </div>
    </figure>
  );
}

/** What was built, as a person would see it, before they approve it. One screen at a time. */
export default function ScreensCard({ id, documents, part, title, seen }: Props) {
  const [chosen, setChosen] = useState<string | null>(null);
  const screens = byScreen(newestScreens(documents, part));
  if (!screens.length) return null;
  const more = screens.some(([name]) => name);
  const first = fitting(screens, title);
  const [open, pictures] = screens.find(([name]) => name === (chosen ?? first)) ?? screens[0]!;
  return (
    <section aria-labelledby="screens" className="rounded-xl border border-rule bg-sheet p-4 sm:p-5 print:hidden">
      <h2 id="screens">How it looks now</h2>
      <p className="text-mute">
        {more
          ? "Pictures of the built app. Any records in them are made up."
          : "Pictures of the built app, taken without its server. Lists may look empty."}
      </p>
      {screens.length > 1 && (
        <div role="group" aria-label="Which screen" className="mt-3 flex flex-wrap gap-2">
          {screens.map(([name]) => (
            <button
              key={name}
              type="button"
              aria-pressed={name === open}
              onClick={() => setChosen(name)}
              className="min-h-9 rounded-full border border-rule px-3 font-semibold aria-pressed:border-ink aria-pressed:bg-ink aria-pressed:text-ground"
            >
              {heading(name)}
            </button>
          ))}
        </div>
      )}
      <div className="mt-3 flex flex-wrap items-start gap-4">
        {pictures.map((picture) => (
          <Picture key={picture.name} id={id} picture={picture} screen={heading(open)} seen={seen} />
        ))}
      </div>
    </section>
  );
}
