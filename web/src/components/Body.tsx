import type { ReactNode } from "react";

interface Props {
  children: ReactNode;
}

export default function Body({ children }: Props) {
  return <div className="mx-auto max-w-6xl space-y-5 px-4 py-6">{children}</div>;
}
