import { useEffect, useRef, useState } from "react";

import { useRunFile } from "../../api/queries";
import type { RunDocument, RunFile } from "../../api/types";
import ErrorNote from "../../components/ErrorNote";
import Markdown from "../../components/Markdown";
import PrototypeLinks from "./PrototypeLinks";

interface Props {
  id: string;
  name: string;
  documents: RunDocument[];
  seen: string;
}

function content(id: string, file: RunFile, seen: string) {
  switch (file.kind) {
    case "markdown":
      // The card has the title already.
      return <Markdown text={file.content.replace(/^\s*# .*\n/, "")} />;
    case "page":
      return (
        <div className="space-y-3">
          <p className="text-mute">The prototype opens in its own tab, at full size.</p>
          <PrototypeLinks id={id} name={file.name} seen={seen} />
        </div>
      );
    case "image":
      return <img src={file.content} alt={file.name} className="max-w-full" />;
    default:
      return <pre className="overflow-x-auto rounded-md bg-soft p-4 text-sm">{file.content}</pre>;
  }
}

export default function DocumentView({ id, name, documents, seen }: Props) {
  const file = useRunFile(id, name, seen);
  const text = useRef<HTMLDivElement>(null);
  const [headings, setHeadings] = useState<{ words: string; deep: boolean }[]>([]);
  const found = () => [...(text.current?.querySelectorAll(".prose h1, .prose h2, .prose h3") ?? [])];
  // The contents of a long document are its headings, as they stand on the page.
  useEffect(() => {
    setHeadings(found().map((one) => ({ words: one.textContent ?? "", deep: one.tagName === "H3" })));
  }, [name, file.data]);
  const title = documents.find((doc) => doc.name === name)?.title ?? name;
  // The browser offers the page's title as the name of the PDF.
  const print = () => {
    const before = document.title;
    document.title = `${id} ${title}`;
    window.print();
    document.title = before;
  };
  return (
    <article aria-labelledby="open-file" className="flex min-w-0 flex-col">
      <header className="flex flex-wrap items-center justify-between gap-x-5 gap-y-1 border-b border-rule px-4 py-3 sm:px-5">
        <h2 id="open-file">{title}</h2>
        {file.data?.kind === "markdown" && (
          <p className="flex flex-wrap gap-x-4 text-sm print:hidden">
            <a href={`/api/runs/${encodeURIComponent(id)}/word?name=${encodeURIComponent(name)}`} download className="underline underline-offset-4">
              Download as Word
            </a>
            <button type="button" onClick={print} className="underline underline-offset-4">
              Print or save as PDF
            </button>
          </p>
        )}
      </header>
      {/* A long document scrolls here, so that the page stays short. */}
      <div className="flex min-w-0 items-start">
      <div ref={text} tabIndex={0} role="region" aria-label={`Text of ${title}`} className="max-h-[80vh] min-w-0 flex-1 overflow-auto px-4 py-4 sm:px-5 print:max-h-none print:overflow-visible print:p-0">
        <ErrorNote error={file.error} />
        {file.data?.control && (
          <table className="mb-4 hidden text-sm print:table">
            <tbody>
              {file.data.control.map(([label, value], row) => (
                <tr key={row}>
                  <th scope="row" className="pr-4 text-left align-top font-semibold">{label}</th>
                  <td>{value}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {file.data ? content(id, file.data, seen) : !file.error && <p role="status" className="text-mute">Opening…</p>}
      </div>
      {headings.length > 2 && (
        <nav aria-label="Contents" className="hidden max-h-[80vh] w-60 shrink-0 overflow-y-auto border-l border-rule py-3 2xl:block print:hidden">
          <p className="px-3 text-sm font-semibold text-mute">Contents</p>
          <ul>
            {headings.map((heading, index) => (
              <li key={index}>
                <button
                  type="button"
                  onClick={() => found()[index]?.scrollIntoView?.({ block: "nearest", behavior: "smooth" })}
                  className={`w-full py-1 pr-3 text-left text-sm hover:bg-soft ${heading.deep ? "pl-6 text-mute" : "pl-3"}`}
                >
                  {heading.words}
                </button>
              </li>
            ))}
          </ul>
        </nav>
      )}
      </div>
    </article>
  );
}
