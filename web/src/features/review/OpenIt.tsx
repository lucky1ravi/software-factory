import type { ReactNode } from "react";

import Icon from "../../components/Icon";
import { screenAddress } from "../run/prototype";

interface Props {
  /** Where the prototype is. */
  prototype: string;
  screen?: string;
  /** What this is about, for people who can't see where the link stands. */
  about?: string;
  className?: string;
  children: ReactNode;
}

/** Opens the prototype, or one of its screens, in a tab of its own. */
export default function OpenIt({ prototype, screen, about, className = "", children }: Props) {
  return (
    <a href={screenAddress(prototype, screen)} target="_blank" rel="noopener noreferrer" className={`link ${className}`}>
      {children} <Icon name="outside" size={15} className="inline align-[-0.15em]" />
      <span className="sr-only">{about && `: ${about}`} (opens in a new tab)</span>
    </a>
  );
}
