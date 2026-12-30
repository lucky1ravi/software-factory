import type { ReactNode } from "react";

import { useHomeRuns } from "../../api/queries";
import Barrier from "../../components/Barrier";
import { BUTTON, LOOKS } from "../../components/Button";
import Icon from "../../components/Icon";
import { nextLink, runLink } from "../../router";
import Title from "./Title";

/** Something that happens now, one after the other. */
export interface Coming {
  who: string;
  /** Here a person is asked again. */
  you?: boolean;
}

interface Props {
  id: string;
  /** What was sent. An approval opens the barrier. Without one, nothing was sent. */
  kind?: "approve" | "send-back" | "answer";
  title: string;
  about?: string;
  coming?: Coming[];
  children?: ReactNode;
}

/** Where to go once their part is done: the next thing that waits for them, or back. */
export function Onward({ id, children }: { id: string; children?: ReactNode }) {
  const next = useHomeRuns().find((run) => run.needs_you && run.id !== id);
  return (
    <p className="flex flex-wrap gap-3">
      {next && (
        <a href={nextLink(next)} className={`${BUTTON} ${LOOKS.main}`}>
          Next for you: {next.title}
          <Icon name="forward" size={18} />
        </a>
      )}
      <a href="#/" className={`${BUTTON} ${next ? LOOKS.plain : LOOKS.main}`}>Back to Today</a>
      {children}
    </p>
  );
}

/** The end of the way: what was done, what happens now, and where to go from here. */
export default function Sent({ id, kind, title, about, coming = [], children }: Props) {
  return (
    <div className="mx-auto max-w-2xl px-4 py-10 sm:py-14">
      <div className="rounded-2xl border border-rule bg-sheet px-5 py-9 shadow-card sm:px-10">
        {kind && (
          <span className="relative mb-6 grid size-16 place-items-center rounded-full bg-oksoft text-ok">
            <span aria-hidden="true" className="ring-out absolute inset-0 rounded-full border-4 border-ok" />
            {kind === "approve" ? <Barrier open size={34} /> : <Icon name={kind === "answer" ? "check" : "sendBack"} size={30} />}
          </span>
        )}
        <Title about={about}>{title}</Title>
        {children}
        {coming.length > 0 && (
          <section aria-labelledby="coming" className="mb-8">
            <h2 id="coming" className="mb-3">What happens now</h2>
            <ol className="one-by-one">
              {coming.map((one, at) => (
                <li key={at} className="relative flex items-center gap-3 pb-3 last:pb-0">
                  {at < coming.length - 1 && <span aria-hidden="true" className="absolute top-6 bottom-0 left-[11px] w-0.5 bg-rule" />}
                  {/* A gate is a box, as everywhere. It isn't pink before it waits for somebody. */}
                  <span aria-hidden="true" className={`grid size-6 shrink-0 place-items-center border-2 ${one.you ? "rounded-md border-edge" : at === 0 ? "rounded-full border-primary" : "rounded-full border-rule"}`}>
                    {at === 0 && !one.you && <span className="size-2 animate-pulse rounded-full bg-primary" />}
                  </span>
                  <span className={one.you || at === 0 ? "font-semibold" : "text-mute"}>{one.who}</span>
                </li>
              ))}
            </ol>
          </section>
        )}
        <Onward id={id}>
          <a href={runLink(id)} className={`${BUTTON} ${LOOKS.quiet}`}>Follow this request</a>
        </Onward>
      </div>
    </div>
  );
}
