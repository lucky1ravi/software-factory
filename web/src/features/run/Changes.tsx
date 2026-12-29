import type { RunDocument } from "../../api/types";
import { runLink } from "../../router";
import { isPicture, isPrototype, openAddress } from "./prototype";
import { isScreen } from "./ScreensCard";

interface Props {
  id: string;
  /** The files that wait for this approval. */
  documents: RunDocument[];
  seen: string;
}

const LINK = "block rounded-md border border-rule px-3 py-1 font-semibold hover:bg-soft";

function Links({ id, seen, title, documents }: Props & { title: string }) {
  if (documents.length === 0) return null;
  return (
    <div>
      <h3>{title}</h3>
      <ul className="mt-1 flex flex-wrap gap-2">
        {documents.map((doc) => (
          <li key={doc.name}>
            {isPrototype(doc) ? (
              <a href={openAddress(id, doc.name, seen)} target="_blank" rel="noopener noreferrer" className={LINK}>
                {doc.title} <span aria-hidden="true">↗</span>
                <span className="sr-only">(opens in a new tab)</span>
              </a>
            ) : (
              <a href={runLink(id, doc.name)} className={LINK}>{doc.title}</a>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Without the pictures. They are looked at together, not one by one. */
export const toRead = (documents: RunDocument[]) => documents.filter((doc) => !isPicture(doc) && !isScreen(doc));

/** What to read, and what is different from the last time somebody decided. */
export default function Changes({ id, seen, documents }: Props) {
  const listed = toRead(documents);
  const links = (title: string, list: RunDocument[]) => <Links id={id} seen={seen} title={title} documents={list} />;
  if (listed.every((doc) => !doc.since)) return links("Read before you decide", listed);
  const since = (what: RunDocument["since"]) => listed.filter((doc) => doc.since === what);
  return (
    <>
      {links("Changed since the last decision", since("changed"))}
      {links("New since the last decision", since("new"))}
      {links("Not changed, and not approved yet", since("same"))}
    </>
  );
}
