import type { ReactNode } from "react";

interface Props {
  title: string;
  text?: ReactNode;
  acts?: ReactNode;
  /** Twelfths of the page's width on a computer. On a phone it's always the whole. */
  wide?: 3 | 4 | 5 | 6 | 7 | 8 | 9;
  children: ReactNode;
}

/** A box with a heading. Put several in a <div className="k-grid">. */
export function Card({ title, text, acts, wide, children }: Props) {
  return (
    <section className={`k-card ${wide ? `w${wide}` : ""}`} aria-label={title}>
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
