import type { ReactNode } from "react";

interface Props {
  title?: string;
  children: ReactNode;
}

export default function Card({ title, children }: Props) {
  return (
    <section className="rounded-2xl bg-sheet p-5 sm:p-6">
      {title && <h2 className="mb-3">{title}</h2>}
      {children}
    </section>
  );
}
