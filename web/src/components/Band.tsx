import { useEffect, type ReactNode } from "react";

interface Props {
  title: string;
  note?: ReactNode;
  children?: ReactNode;
}

/** The dark top of a page: what this page is, and what matters on it. */
export default function Band({ title, note, children }: Props) {
  // The browser tab and a screen reader name the page by this.
  useEffect(() => {
    document.title = `${title} - Software factory`;
  }, [title]);
  return (
    <div className="bg-band pb-7 text-on">
      <div className="mx-auto max-w-6xl px-4 pt-3">
        <h1>{title}</h1>
        {note && <p className="mt-2 max-w-[65ch] text-lg text-onmute">{note}</p>}
        {children}
      </div>
    </div>
  );
}
