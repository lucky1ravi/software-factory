import type { RunDocument } from "../../api/types";
import Card from "../../components/Card";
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
    <Card title="Prototype" about="A first version to click through. Its data is made up." tools={<PrototypeLinks id={id} name={page.name} seen={seen} />}>
      {pictures.length > 0 && (
        <details>
          <summary className="font-semibold">Screen pictures ({pictures.length})</summary>
          <dl className="mt-3 grid gap-y-2 sm:grid-cols-[6rem_minmax(0,1fr)]">
            {byScreen(pictures).map(([screen, list]) => (
              <div key={screen} className="contents">
                <dt className="font-semibold text-mute">{screen}</dt>
                <dd className="flex flex-wrap gap-x-4 gap-y-1">
                  {list.map((picture) => (
                    <a key={picture.name} href={runLink(id, picture.name)} className="link">
                      {picture.title.replace(/^\w+:?\s*/, "") || picture.title}
                    </a>
                  ))}
                </dd>
              </div>
            ))}
          </dl>
        </details>
      )}
    </Card>
  );
}
