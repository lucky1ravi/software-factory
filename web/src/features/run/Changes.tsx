import type { RunDocument } from "../../api/types";
import { runLink } from "../../router";

interface Props {
  id: string;
  /** The files that wait for this approval. */
  documents: RunDocument[];
}

function Links({ id, title, documents }: Props & { title: string }) {
  if (documents.length === 0) return null;
  return (
    <div>
      <h3>{title}</h3>
      <ul className="mt-1 flex flex-wrap gap-2">
        {documents.map((doc) => (
          <li key={doc.name}>
            <a href={runLink(id, doc.name)} className="block rounded-lg bg-soft px-3 py-1.5 font-semibold underline underline-offset-4">
              {doc.title}
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** What to read, and what is different from the last time somebody decided. */
export default function Changes({ id, documents }: Props) {
  if (documents.every((doc) => !doc.since)) return <Links id={id} title="Read before you decide" documents={documents} />;
  const since = (what: RunDocument["since"]) => documents.filter((doc) => doc.since === what);
  return (
    <>
      <Links id={id} title="Changed since the last decision" documents={since("changed")} />
      <Links id={id} title="New since the last decision" documents={since("new")} />
      <Links id={id} title="Not changed, and not approved yet" documents={since("same")} />
    </>
  );
}
