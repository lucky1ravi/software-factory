import { useEffect, type ReactNode } from "react";

interface Props {
  title: string;
  note?: ReactNode;
  /** Where this page is, above its name. */
  above?: ReactNode;
  children?: ReactNode;
}

/** The head of a page: what this page is, and what matters on it. */
export default function Band({ title, note, above, children }: Props) {
  // The browser tab and a screen reader name the page by this.
  useEffect(() => {
    document.title = `${title} - Software factory`;
  }, [title]);
  return (
    <div className="border-b border-rule bg-sheet">
      <div className="mx-auto max-w-7xl px-4 py-4">
        {above}
        <h1 className="first-letter:uppercase">{title}</h1>
        {note && <p className="mt-1 max-w-[70ch] text-mute">{note}</p>}
        {children}
      </div>
    </div>
  );
}
