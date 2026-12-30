import { useEffect, useRef, useState, type ReactNode } from "react";

import type { Detail, RunDocument } from "../../api/types";
import Band from "../../components/Band";
import { IconButton } from "../../components/Button";
import Sheet from "../../components/Sheet";
import { runLink } from "../../router";
import { useKept } from "../../useKept";
import { sections } from "./documentGroups";
import DocumentView from "./DocumentView";
import { startFile } from "./startFile";

interface ListProps {
  id: string;
  documents: RunDocument[];
  open: string | null;
  /** It stands beside the document, and not over it. */
  docked?: boolean;
  onGo?: () => void;
}

/** Everything that can be read, by the stage of the work that it belongs to. */
function DocumentList({ id, documents, open, docked = false, onGo }: ListProps) {
  const [wanted, setWanted] = useState("");
  const list = useRef<HTMLElement>(null);
  // Sections the person opened or closed. The others are open where the shown file is.
  const [chosen, setChosen] = useState<Record<string, boolean>>({});
  // Choosing another file brings its section into sight, also one closed before.
  useEffect(() => setChosen((before) => Object.fromEntries(Object.entries(before).filter(([, opened]) => opened))), [open]);
  useEffect(() => {
    const here = list.current?.querySelector<HTMLElement>("[aria-current]");
    if (list.current && here) list.current.scrollTop = here.offsetTop - list.current.clientHeight / 2;
  }, [open]);
  const word = wanted.trim().toLowerCase();
  const grouped = sections(documents.filter((doc) => doc.title.toLowerCase().includes(word)));
  const links = (files: RunDocument[]) => (
    <ul>
      {files.map((doc) => (
        <li key={doc.name}>
          <a
            href={runLink(id, doc.name)}
            onClick={onGo}
            aria-current={doc.name === open ? "true" : undefined}
            className="flex min-h-8 items-center justify-between gap-2 rounded-lg px-2.5 py-1 text-sm transition-colors hover:bg-soft aria-[current=true]:bg-chosen aria-[current=true]:font-semibold aria-[current=true]:text-primary pointer-coarse:min-h-11"
          >
            {doc.title}
            {doc.new && <New />}
          </a>
        </li>
      ))}
    </ul>
  );
  const fold = (key: string, title: string, files: RunDocument[], inside: ReactNode) => {
    const shown = word !== "" || (chosen[key] ?? files.some((doc) => doc.name === open));
    return (
      <details key={key} open={shown}>
        <summary
          className="flex min-h-9 items-center rounded-lg px-2 text-sm font-semibold hover:bg-soft pointer-coarse:min-h-11"
          onClick={(event) => {
            event.preventDefault();
            setChosen({ ...chosen, [key]: !shown });
          }}
        >
          <span className="grow">{title}</span>
          {!shown && files.some((doc) => doc.new) && <New />}
          <span className="ml-2 font-normal text-mute tabular-nums">{files.length}</span>
        </summary>
        <div className="mb-1 pl-3">{inside}</div>
      </details>
    );
  };
  const search = documents.length > 12 && (
    <input type="search" aria-label="Find a document" placeholder="Find a document" value={wanted} onChange={(event) => setWanted(event.target.value)} />
  );
  return (
    <>
      {docked && <header className="flex h-15 shrink-0 items-center border-b border-rule pr-3 pl-12">{search || <h2>Documents</h2>}</header>}
      {!docked && search && <div className="mb-2">{search}</div>}
      <nav ref={list} aria-label="Documents" className={`relative min-h-0 flex-1 overflow-y-auto [scrollbar-width:thin] ${docked ? "p-2" : ""}`}>
        {grouped.map((section) =>
          fold(
            section.name,
            section.name,
            [...section.documents, ...section.tasks.flatMap((task) => task.documents)],
            <>
              {links(section.documents)}
              {section.tasks.map((task) => fold(`${section.name}/${task.name}`, task.name, task.documents, links(task.documents)))}
            </>,
          ),
        )}
        {grouped.length === 0 && <p role="status" className="px-2 text-mute">No document has this in its name.</p>}
      </nav>
    </>
  );
}

/** What there is to read. The list can go away, so that the text has the whole width. */
export default function Documents({ detail, file }: { detail: Detail; file: string | null }) {
  const { seen, summary } = detail;
  // The prototype and its pictures have their own card.
  const documents = detail.documents.filter((doc) => doc.group !== "Prototype");
  const open = file ?? startFile(documents);
  const [docked, setDocked] = useKept("documents-list", true);
  const [listed, setListed] = useState(false);
  if (!open) return <Band title="Documents" note="There is nothing to read yet. Each agent adds its document here when it is done." />;
  // One after the other as the list has them, so that "Next" is the one under it.
  const inOrder = sections(documents).flatMap((section) => [...section.documents, ...section.tasks.flatMap((task) => task.documents)]);
  const list = { id: summary.id, documents, open };
  return (
    <div className="flex items-start gap-5 sm:px-5 sm:py-5 lg:px-6 print:block print:p-0">
      {/* It is over the list, or beside the title, and it never moves. So another click on the same spot undoes the last one. */}
      <div className="sticky top-[calc(var(--bar)+var(--tabs)+1.25rem)] z-[5] -mr-5 hidden w-0 @4xl/main:block print:hidden">
        <div className="absolute top-[0.8125rem] left-1.5">
          <IconButton icon={docked ? "fold" : "unfold"} label={docked ? "Hide the list" : "Show the list"} aria-expanded={docked} onClick={() => setDocked(!docked)} />
        </div>
      </div>
      {docked && (
        <aside className="sticky top-[calc(var(--bar)+var(--tabs)+1.25rem)] hidden max-h-[calc(100dvh-var(--bar)-var(--tabs)-2.5rem)] w-[clamp(17rem,19cqw,24rem)] shrink-0 flex-col rounded-2xl border border-rule bg-sheet shadow-card @4xl/main:flex print:hidden">
          <DocumentList {...list} docked />
        </aside>
      )}
      <DocumentView
        id={summary.id}
        name={open}
        doc={detail.documents.find((doc) => doc.name === open)}
        documents={inOrder}
        seen={seen}
        listed={docked}
        before={
          <span className="contents @4xl/main:hidden print:hidden">
            <IconButton icon="requests" label="All documents" aria-expanded={listed} onClick={() => setListed(true)} />
          </span>
        }
      />
      {listed && (
        <Sheet title="Documents" onClose={() => setListed(false)}>
          <DocumentList {...list} onGo={() => setListed(false)} />
        </Sheet>
      )}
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
