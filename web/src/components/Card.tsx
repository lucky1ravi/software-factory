import { useId, type ReactNode } from "react";

interface Props {
  title?: string;
  about?: ReactNode;
  /** In front of the title, such as whether it waits for this person. */
  tag?: ReactNode;
  /** What stands at the right of the title, such as a button. */
  tools?: ReactNode;
  children?: ReactNode;
}

/** One thing on a page, with its name and what can be done with it. */
export default function Card({ title, about, tag, tools, children }: Props) {
  const name = useId();
  return (
    <section aria-labelledby={title && name} className="rounded-xl border border-rule bg-sheet p-4 shadow-card sm:p-5">
      {title && (
        <header className={`flex flex-wrap items-start justify-between gap-x-4 gap-y-3 ${children ? "mb-4" : ""}`}>
          <div className="min-w-0 flex-1 basis-64">
            {tag && <p className="mb-1.5">{tag}</p>}
            <h2 id={name}>{title}</h2>
            {about && <p className="max-w-[75ch] text-mute">{about}</p>}
          </div>
          {tools}
        </header>
      )}
      {children}
    </section>
  );
}
