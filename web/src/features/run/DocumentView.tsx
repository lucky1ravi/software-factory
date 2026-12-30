import { useEffect, useRef, useState, type ReactNode } from "react";

import { useRunFile } from "../../api/queries";
import type { RunDocument } from "../../api/types";
import { BUTTON, IconButton, LOOKS } from "../../components/Button";
import Icon from "../../components/Icon";
import Tag from "../../components/Tag";
import Tip from "../../components/Tip";
import { useTitle } from "../../components/useTitle";
import { runLink } from "../../router";
import DocumentText from "./DocumentText";

interface Props {
  id: string;
  name: string;
  /** What is known about it. Something that isn't in the list, such as a picture, has a name too. */
  doc?: RunDocument;
  /** All that can be read, in the order of the list. */
  documents: RunDocument[];
  seen: string;
  /** What stands in front of the title, such as the button for the list. */
  before?: ReactNode;
  /** The list has its own column. Without it, its button stands at the left of the title. */
  listed?: boolean;
}

interface Heading {
  words: string;
  deep: boolean;
}

/** The way through a long document: its headings, with the one that is being read. */
function Contents({ headings, now, onGo }: { headings: Heading[]; now: number; onGo: (at: number) => void }) {
  return (
    <ul className="border-l border-rule">
      {headings.map((heading, at) => (
        <li key={at}>
          <button
            type="button"
            aria-current={at === now ? "location" : undefined}
            onClick={() => onGo(at)}
            className={`-ml-px w-full border-l-2 border-transparent py-1 pr-1 text-left text-sm leading-snug text-mute transition-colors hover:text-ink aria-[current]:border-primary aria-[current]:font-semibold aria-[current]:text-primary pointer-coarse:py-2.5 ${heading.deep ? "pl-6" : "pl-3"}`}
          >
            {heading.words}
          </button>
        </li>
      ))}
    </ul>
  );
}

/** One document to read from the start to the end. */
export default function DocumentView({ id, name, doc, documents, seen, before, listed = false }: Props) {
  const file = useRunFile(id, name, seen).data;
  const page = useRef<HTMLElement>(null);
  const [headings, setHeadings] = useState<Heading[]>([]);
  const [now, setNow] = useState(0);
  const found = () => [...(page.current?.querySelectorAll<HTMLElement>(".prose h1, .prose h2, .prose h3") ?? [])];
  // The contents of a long document are its headings, as they stand on the page.
  useEffect(() => {
    setHeadings(found().map((one) => ({ words: one.textContent ?? "", deep: one.tagName === "H3" })));
    setNow(0);
  }, [name, file]);
  useEffect(() => {
    // The last heading that went past the top is the one that is being read.
    const look = () => setNow(Math.max(0, found().filter((one) => one.getBoundingClientRect().top < 180).length - 1));
    window.addEventListener("scroll", look, { passive: true });
    return () => window.removeEventListener("scroll", look);
  }, []);
  const at = documents.findIndex((one) => one.name === name);
  const title = doc?.title ?? name;
  useTitle(title);
  // Another document starts at its top. It takes the place of the last one, so the browser wouldn't move.
  useEffect(() => {
    document.documentElement.scrollTop = 0;
  }, [name]);
  // The browser offers the page's title as the name of the PDF.
  const print = () => {
    const usual = document.title;
    document.title = `${id} ${title}`;
    window.print();
    document.title = usual;
  };
  const go = (to: number) => found()[to]?.scrollIntoView?.({ block: "start", behavior: "smooth" });
  const isLong = headings.length > 2;
  const sides = `px-4 sm:px-8 print:px-0 ${listed ? "" : "@4xl/main:pl-12"}`;
  // The text comes first. Its contents stand beside it only where it still has enough room.
  const [aside, above] = listed ? ["@min-[84rem]/main:block", "@min-[84rem]/main:hidden"] : ["@min-[66rem]/main:block", "@min-[66rem]/main:hidden"];
  const contents = <Contents headings={headings} now={now} onGo={go} />;
  const near = (other: RunDocument | undefined, way: "Previous" | "Next") =>
    other && (
      <a href={runLink(id, other.name)} className={`group min-w-0 flex-1 rounded-xl border border-rule px-4 py-3 transition-colors hover:border-primary hover:bg-chosen ${way === "Next" ? "text-right" : ""}`}>
        <span className="block text-sm text-mute">{way}<span className="sr-only">:</span> </span>
        <span className="block truncate font-semibold group-hover:text-primary">{other.title}</span>
      </a>
    );
  return (
    <>
      <article ref={page} aria-labelledby="open-file" className="reading min-w-0 flex-1 bg-sheet sm:rounded-2xl sm:border sm:border-rule sm:shadow-card print:border-0 print:shadow-none">
        <header className={`flex flex-wrap items-center gap-x-3 gap-y-2 border-b border-rule py-3 print:mb-4 ${sides}`}>
          {before}
          <div className="min-w-0 flex-1 basis-56">
            <h1 id="open-file" className="text-xl">{title}</h1>
          </div>
          {doc?.new && <span className="print:hidden"><Tag tone="attnsoft">{doc.since === "changed" ? "Changed" : "New"}</Tag></span>}
          <div className="flex items-center gap-1 print:hidden">
            {file?.kind === "markdown" && (
              <>
                <Tip words="Download as Word">
                  <a href={`/api/runs/${encodeURIComponent(id)}/word?name=${encodeURIComponent(name)}`} download aria-label="Download as Word" className={`${BUTTON} ${LOOKS.quiet}`}>
                    <Icon name="download" />
                    <span className="hidden sm:inline">Word</span>
                  </a>
                </Tip>
                <IconButton icon="print" label="Print or save as PDF" onClick={print} />
              </>
            )}
            {document.fullscreenEnabled && (
              <IconButton
                icon="larger"
                label="Full screen"
                onClick={() => void (document.fullscreenElement ? document.exitFullscreen() : page.current?.requestFullscreen())}
              />
            )}
          </div>
        </header>
        <div className={`pt-6 pb-8 print:py-0 ${sides}`}>
          {isLong && (
            <details className={`mb-6 rounded-xl bg-soft px-4 py-2.5 print:hidden ${above}`}>
              <summary className="font-semibold">Contents</summary>
              <div className="pt-2 pb-1">{contents}</div>
            </details>
          )}
          <DocumentText id={id} name={name} seen={seen} />
        </div>
        {at >= 0 && documents.length > 1 && (
          <nav aria-label="Other documents" className={`flex gap-3 border-t border-rule py-4 print:hidden ${sides}`}>
            {near(documents[at - 1], "Previous")}
            {near(documents[at + 1], "Next")}
          </nav>
        )}
      </article>
      {isLong && (
        <nav
          aria-label="Contents"
          className={`sticky top-[calc(var(--bar)+var(--tabs)+1.25rem)] hidden max-h-[calc(100dvh-var(--bar)-var(--tabs)-2.5rem)] w-[clamp(14rem,15cqw,19rem)] shrink-0 overflow-y-auto [scrollbar-width:thin] print:hidden ${aside}`}
        >
          <h2 className="mb-2 text-sm text-mute">Contents</h2>
          {contents}
        </nav>
      )}
    </>
  );
}
