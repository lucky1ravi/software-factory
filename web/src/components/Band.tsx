import type { ReactNode } from "react";

import { useTitle } from "./useTitle";

interface Props {
  title: string;
  note?: ReactNode;
  /** What stands at the right, such as a button. */
  tools?: ReactNode;
  children?: ReactNode;
}

/** The head of a page: what this page is, and what matters on it. */
export default function Band({ title, note, tools, children }: Props) {
  useTitle(title);
  return (
    <header className="flex flex-wrap items-start justify-between gap-x-6 gap-y-3 px-4 pt-6 sm:px-6 lg:px-8">
      <div className="min-w-0 flex-1">
        <h1 className="first-letter:uppercase">{title}</h1>
        {note && <p className="mt-1 max-w-[70ch] text-mute">{note}</p>}
        {children}
      </div>
      {tools}
    </header>
  );
}
