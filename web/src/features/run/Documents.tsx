import { useEffect, useRef, useState, type ReactNode } from "react";

import type { RunDocument } from "../../api/types";
import { runLink } from "../../router";
import { sections } from "./documentGroups";
import DocumentView from "./DocumentView";
import { startFile } from "./startFile";

interface Props {
  id: string;
  documents: RunDocument[];
  /** The file that the address names, if it names one. */
  file: string | null;
  seen: string;
}

/** A list of what there is to read, with the chosen one beside it. */
export default function Documents({ id, documents, file, seen }: Props) {
  const top = useRef<HTMLDivElement>(null);
  const open = file ?? startFile(documents);
  // A link higher up the page chose a file: bring the reader into sight.
  useEffect(() => {
    if (file) top.current?.scrollIntoView?.({ block: "nearest", behavior: "smooth" });
  }, [file]);
  // Sections the person opened or closed. The others are open where the shown file is.
  const [chosen, setChosen] = useState<Record<string, boolean>>({});
  // Choosing another file brings its section into sight, also one closed before.
  useEffect(() => setChosen((before) => Object.fromEntries(Object.entries(before).filter(([, opened]) => opened))), [open]);
  // The prototype and its pictures have their own card.
  const grouped = sections(documents.filter((doc) => doc.group !== "Prototype"));
  const list = (files: RunDocument[]) => (
    <ul>
      {files.map((doc) => (
        <li key={doc.name}>
          <a
            href={runLink(id, doc.name)}
            aria-current={doc.name === open ? "true" : undefined}
            className="flex items-center justify-between gap-2 border-l-2 border-transparent px-3 py-1.5 hover:bg-soft aria-[current=true]:border-primary aria-[current=true]:bg-soft aria-[current=true]:font-semibold"
          >
            {doc.title}
            {doc.new && <New />}
          </a>
        </li>
      ))}
    </ul>
  );
  const fold = (key: string, title: string, files: RunDocument[], inside: ReactNode, className: string) => {
    const shown = chosen[key] ?? files.some((doc) => doc.name === open);
    return (
      <details key={key} open={shown}>
        <summary
          className={`flex cursor-pointer list-none items-center gap-2 py-1.5 pr-3 hover:bg-soft ${className}`}
          onClick={(event) => {
            event.preventDefault();
            setChosen({ ...chosen, [key]: !shown });
          }}
        >
          <span aria-hidden="true" className={`w-3 text-mute transition-transform ${shown ? "rotate-90" : ""}`}>›</span>
          <span className="grow">{title}</span>
          {!shown && files.some((doc) => doc.new) && <New />}
          <span className="text-sm font-normal text-mute">{files.length}</span>
        </summary>
        {inside}
      </details>
    );
  };
  return (
    <div
      ref={top}
      className="grid overflow-hidden rounded-xl border border-rule bg-sheet md:grid-cols-[14rem_minmax(0,1fr)] xl:grid-cols-[18rem_minmax(0,1fr)] print:block print:border-0"
    >
      <nav aria-label="Documents" className="max-h-64 overflow-y-auto border-b border-rule py-3 md:max-h-[85vh] md:border-r md:border-b-0 print:hidden">
        <h2 className="mb-1 px-3">Documents</h2>
        {grouped.map((section) =>
          fold(
            section.name,
            section.name,
            [...section.documents, ...section.tasks.flatMap((task) => task.documents)],
            <>
              {list(section.documents)}
              {section.tasks.map((task) =>
                fold(`${section.name}/${task.name}`, task.name, task.documents, <div className="pl-3">{list(task.documents)}</div>, "pl-5"),
              )}
            </>,
            "pl-3 font-semibold",
          ),
        )}
      </nav>
      {open && <DocumentView id={id} name={open} documents={documents} seen={seen} />}
    </div>
  );
}

function New() {
  return (
    <span className="size-2 shrink-0 rounded-full bg-attn">
      <span className="sr-only">New</span>
    </span>
  );
}
