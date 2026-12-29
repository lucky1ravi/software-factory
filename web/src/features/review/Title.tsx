import { useEffect, useRef, type ReactNode } from "react";

interface Props {
  children: ReactNode;
  about?: ReactNode;
}

/** The one question of a step. A new step starts here, for the eyes and for the keyboard. */
export default function Title({ children, about }: Props) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    document.documentElement.scrollTop = 0;
    heading.current?.focus({ preventScroll: true });
  }, []);
  return (
    <div className="mb-5">
      <h1 ref={heading} tabIndex={-1} className="text-[clamp(1.5rem,3vw,2rem)] leading-tight focus:outline-none">{children}</h1>
      {about && <p className="mt-2 max-w-[62ch] text-base text-mute">{about}</p>}
    </div>
  );
}
