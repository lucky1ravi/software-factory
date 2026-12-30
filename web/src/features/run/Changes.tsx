import type { RunDocument } from "../../api/types";
import Icon from "../../components/Icon";
import { runLink } from "../../router";
import { isPicture, isPrototype, openAddress } from "./prototype";
import { isScreen } from "./ScreensCard";

interface Props {
  id: string;
  /** The files that wait for this approval. */
  documents: RunDocument[];
  seen: string;
  /** Shows a document here, instead of leading to it. */
  onOpen?: (name: string) => void;
}

const LINK = "inline-flex min-h-9 items-center gap-2 rounded-lg border border-rule px-3 py-1 font-medium transition-colors hover:border-primary hover:bg-chosen pointer-coarse:min-h-11";

function Links({ id, seen, title, documents, onOpen }: Props & { title: string }) {
  if (documents.length === 0) return null;
  return (
    <div>
      <h3 className="mb-1.5">{title}</h3>
      <ul className="flex flex-wrap gap-2">
        {documents.map((doc) => (
          <li key={doc.name}>
            {isPrototype(doc) ? (
              <a href={openAddress(id, doc.name, seen)} target="_blank" rel="noopener noreferrer" className={LINK}>
                {doc.title} <Icon name="outside" size={16} className="text-mute" />
                <span className="sr-only">(opens in a new tab)</span>
              </a>
            ) : (
              <a
                href={runLink(id, doc.name)}
                onClick={(event) => {
                  if (!onOpen || event.ctrlKey || event.metaKey || event.shiftKey) return;
                  event.preventDefault();
                  onOpen(doc.name);
                }}
                className={LINK}
              >
                <Icon name="document" size={16} className="text-mute" />
                {doc.title}
              </a>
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
export default function Changes({ documents, ...rest }: Props) {
  const listed = toRead(documents);
  const links = (title: string, list: RunDocument[]) => <Links title={title} documents={list} {...rest} />;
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
