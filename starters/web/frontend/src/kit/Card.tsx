import type { ReactNode } from "react";

interface Props {
  title: string;
  text?: ReactNode;
  acts?: ReactNode;
  /** Twelfths of the page's width on a computer. On a phone it's always the whole. */
  wide?: 3 | 4 | 5 | 6 | 7 | 8 | 9;
  /** For a list, which goes to the edges of the box. */
  flush?: boolean;
  children: ReactNode;
}

/** A box with a heading. Put several in a <div className="k-grid">. */
export function Card({ title, text, acts, wide, flush, children }: Props) {
  return (
    <section className={`k-card ${wide ? `w${wide}` : ""} ${flush ? "flush" : ""}`} aria-label={title}>
      <header>
        <div>
          <h2>{title}</h2>
          {text && <p>{text}</p>}
        </div>
        {acts}
      </header>
      <div className="k-in">{children}</div>
    </section>
  );
}
