import { useRunFile } from "../../api/queries";
import type { RunDocument } from "../../api/types";

interface Props {
  id: string;
  documents: RunDocument[];
  seen: string;
}

const PICTURE = /screens\/(desktop|phone)\.png$/;

/** The newest pictures of the built screen: those of the last task that has any. */
export function newestScreens(documents: RunDocument[]): RunDocument[] {
  const pictures = documents.filter((doc) => PICTURE.test(doc.name));
  const place = (name: string) => name.replace(PICTURE, "");
  const places = pictures.map((doc) => place(doc.name));
  places.sort((a, b) => a.localeCompare(b, "en", { numeric: true }));
  return pictures.filter((doc) => place(doc.name) === places.at(-1));
}

function Picture({ id, picture, seen }: { id: string; picture: RunDocument; seen: string }) {
  const file = useRunFile(id, picture.name, seen);
  const phone = picture.name.endsWith("phone.png");
  const title = phone ? "On a phone" : "On a computer";
  return (
    <figure className={phone ? "w-40 shrink-0" : "min-w-0 flex-1 basis-80"}>
      <figcaption className="mb-1 font-semibold text-mute">{title}</figcaption>
      <div tabIndex={0} role="region" aria-label={title} className="max-h-96 overflow-auto rounded-md border border-rule">
        {file.data ? (
          <img src={file.data.content} alt={`The built screen ${title.toLowerCase()}`} className="w-full" />
        ) : (
          <p role="status" className="p-3 text-mute">{file.error ? "This picture can't be opened." : "Opening…"}</p>
        )}
      </div>
    </figure>
  );
}

/** What was built, as a person would see it, before they approve it. */
export default function ScreensCard({ id, documents, seen }: Props) {
  const pictures = newestScreens(documents);
  if (!pictures.length) return null;
  return (
    <section aria-labelledby="screens" className="rounded-xl border border-rule bg-sheet p-4 sm:p-5 print:hidden">
      <h2 id="screens">How it looks now</h2>
      <p className="text-mute">Pictures of the built app, taken without its server. Lists may look empty.</p>
      <div className="mt-3 flex flex-wrap items-start gap-4">
        {pictures.map((picture) => (
          <Picture key={picture.name} id={id} picture={picture} seen={seen} />
        ))}
      </div>
    </section>
  );
}
