import { useEffect, useRef, type ReactNode } from "react";

interface Props {
  children: ReactNode;
  /** What a person has to know before they read it. */
  lead?: ReactNode;
  about?: ReactNode;
}

/** The one question of a step. A new step starts here, for the eyes and for the keyboard. */
export default function Title({ children, lead, about }: Props) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    document.documentElement.scrollTop = 0;
    heading.current?.focus({ preventScroll: true });
  }, []);
  return (
    <header className="mb-6">
      {lead && <p className="mb-2 max-w-[62ch] text-base">{lead}</p>}
      <h1 ref={heading} tabIndex={-1} className="max-w-[36ch] text-[clamp(1.375rem,2.4vw,1.75rem)] leading-tight focus:outline-none">{children}</h1>
      {about && <p className="mt-2 max-w-[62ch] text-base text-mute">{about}</p>}
    </header>
  );
}
