import type { Why } from "../../api/types";
import Markdown from "../../components/Markdown";

interface Props {
  why: Why;
  /** The full wording of the check or the agent, for those who want it. */
  details: string;
  /** A gate or a question is everyday work, so its help stays folded away. */
  routine: boolean;
}

/** In plain words: why the run waits, and what each button does. */
export default function WhyWaiting({ why, details, routine }: Props) {
  const choices = (
    <dl className="space-y-1">
      {why.choices.map((choice) => (
        <div key={choice.name} className="sm:flex sm:gap-3">
          <dt className="shrink-0 font-semibold sm:w-44">{choice.name}</dt>
          <dd className="text-mute">{choice.does}</dd>
        </div>
      ))}
    </dl>
  );
  return (
    <div className="space-y-3">
      {!routine && <p className="max-w-prose">{why.happened}</p>}
      {why.choices.length > 0 &&
        (routine ? (
          <details>
            <summary className="cursor-pointer font-semibold">What each button does</summary>
            <div className="mt-2">{choices}</div>
          </details>
        ) : (
          choices
        ))}
      {details && (
        <details>
          <summary className="cursor-pointer font-semibold">The exact words of the check</summary>
          <div className="mt-2">
            <Markdown text={details} />
          </div>
        </details>
      )}
    </div>
  );
}
