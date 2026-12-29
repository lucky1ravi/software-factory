import type { ReactNode } from "react";

interface Props {
  children: ReactNode;
}

export default function Body({ children }: Props) {
  return <div className="space-y-5 px-4 py-6 sm:px-6 lg:px-8">{children}</div>;
}
