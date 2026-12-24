import { useEffect, useRef } from "react";

import type { RunDocument } from "../../api/types";
import { runLink } from "../../router";
import DocumentView from "./DocumentView";
import { startFile } from "./startFile";

interface Props {
  id: string;
  documents: RunDocument[];
  /** The file that the address names, if it names one. */
  file: string | null;
  seen: string;
}

const MAIN = "Documents";

/** A list of what there is to read, with the chosen one beside it. */
export default function Documents({ id, documents, file, seen }: Props) {
  const top = useRef<HTMLDivElement>(null);
  const open = file ?? startFile(documents);
  // A link higher up the page chose a file: bring the reader into sight.
  useEffect(() => {
    if (file) top.current?.scrollIntoView?.({ block: "nearest", behavior: "smooth" });
  }, [file]);
  // The prototype and its pictures have their own card.
  const listed = documents.filter((doc) => doc.group !== "Prototype");
  const groups = [...new Set(listed.map((doc) => doc.group))];
  const list = (group: string) => (
    <ul>
      {listed.filter((doc) => doc.group === group).map((doc) => (
        <li key={doc.name}>
          <a
            href={runLink(id, doc.name)}
            aria-current={doc.name === open ? "true" : undefined}
            className="flex items-center justify-between gap-2 border-l-2 border-transparent px-3 py-1.5 hover:bg-soft aria-[current=true]:border-primary aria-[current=true]:bg-soft aria-[current=true]:font-semibold"
          >
            {doc.title}
            {doc.new && <span className="size-2 shrink-0 rounded-full bg-attn"><span className="sr-only">New</span></span>}
          </a>
        </li>
      ))}
    </ul>
  );
  return (
    <div
      ref={top}
      className="grid overflow-hidden rounded-xl border border-rule bg-sheet md:grid-cols-[14rem_minmax(0,1fr)] print:block print:border-0"
    >
      <nav aria-label="Documents" className="max-h-64 overflow-y-auto border-b border-rule py-3 md:max-h-[80vh] md:border-r md:border-b-0 print:hidden">
        <h2 className="mb-1 px-3">Documents</h2>
        {groups.map((group) =>
          group === MAIN ? (
            <div key={group}>{list(group)}</div>
          ) : (
            <details key={group} className="mt-2">
              <summary className="px-3 py-1 font-semibold text-mute">{group}</summary>
              {list(group)}
            </details>
          ),
        )}
      </nav>
      {open && <DocumentView id={id} name={open} documents={documents} seen={seen} />}
    </div>
  );
}
