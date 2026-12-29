import { useEffect, useRef, useState, type RefObject } from "react";

import { screenAddress } from "../run/prototype";
import OpenIt from "./OpenIt";

interface Props {
  prototype: string;
  screen?: string;
  frame: RefObject<HTMLIFrameElement>;
}

/** The prototype itself in the size of a phone. It can be used right here. */
function Phone({ prototype, screen, frame }: Props) {
  // Only where it starts. After that it moves without being loaded again.
  const [first] = useState(screenAddress(prototype, screen));
  return (
    <aside aria-label="Prototype" className="sticky top-6 hidden lg:block">
      <div className="h-[34rem] w-[18.5rem] overflow-hidden rounded-[2rem] border-8 border-[color:light-dark(#1b2433,#2a3855)] bg-white">
        {/* As wide as a real phone, and then drawn smaller to fit. */}
        <iframe
          ref={frame}
          src={first}
          title="The prototype, with made-up data"
          loading="lazy"
          className="h-[45.2rem] w-[24rem] origin-top-left scale-[0.73]"
        />
      </div>
      <p className="mt-2 text-center text-sm text-mute">
        You can click in it. <OpenIt prototype={prototype} screen={screen}>Open it large</OpenIt>
      </p>
    </aside>
  );
}

/**
 * The prototype beside a step that it can explain, and a way to show one of its screens.
 * Without a screen of its own, a step leaves the phone as the person left it.
 */
export function usePhone(prototype: string, there: boolean, step: number, screen?: string) {
  const frame = useRef<HTMLIFrameElement>(null);
  const was = useRef(false);
  const show = (name?: string) => {
    // A narrow window has no phone, so nothing is loaded for it. `replace` keeps the
    // browser's Back button for the review.
    if (name && frame.current?.offsetParent) {
      frame.current.contentWindow?.location.replace(screenAddress(prototype, name));
    }
  };
  useEffect(() => {
    // A phone that has just come in shows the right screen already.
    if (was.current) show(screen);
    was.current = there;
  }, [step]);
  return { show, phone: there && <Phone prototype={prototype} screen={screen} frame={frame} /> };
}
