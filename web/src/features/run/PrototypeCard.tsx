import type { RunDocument } from "../../api/types";
import { runLink } from "../../router";
import { byScreen, isPicture, isPrototype } from "./prototype";
import PrototypeLinks from "./PrototypeLinks";

interface Props {
  id: string;
  documents: RunDocument[];
  seen: string;
}

/** The thing to try: one link to it, a copy to keep, and its pictures on request. */
export default function PrototypeCard({ id, documents, seen }: Props) {
  const page = documents.find(isPrototype);
  if (!page) return null;
  const pictures = documents.filter(isPicture);
  return (
    <section aria-labelledby="prototype" className="rounded-xl border border-rule bg-sheet p-4 sm:p-5 print:hidden">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 id="prototype">Prototype</h2>
          <p className="text-mute">A first version to click through. Its data is made up.</p>
        </div>
        <PrototypeLinks id={id} name={page.name} seen={seen} />
      </div>
      {pictures.length > 0 && (
        <details className="mt-3 border-t border-rule pt-3">
          <summary className="font-semibold">Screen pictures ({pictures.length})</summary>
          <dl className="mt-2 grid gap-y-2 sm:grid-cols-[6rem_minmax(0,1fr)]">
            {byScreen(pictures).map(([screen, list]) => (
              <div key={screen} className="contents">
                <dt className="font-semibold text-mute">{screen}</dt>
                <dd className="flex flex-wrap gap-x-4 gap-y-1">
                  {list.map((picture) => (
                    <a key={picture.name} href={runLink(id, picture.name)} className="underline underline-offset-4">
                      {picture.title.replace(/^\w+:?\s*/, "") || picture.title}
                    </a>
                  ))}
                </dd>
              </div>
            ))}
          </dl>
        </details>
      )}
    </section>
  );
}
