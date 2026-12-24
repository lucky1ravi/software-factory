import type { ReactNode } from "react";

interface Props {
  title?: string;
  children: ReactNode;
}

export default function Card({ title, children }: Props) {
  return (
    <section className="rounded-xl border border-rule bg-sheet p-4 sm:p-5">
      {title && <h2 className="mb-3">{title}</h2>}
      {children}
    </section>
  );
}
