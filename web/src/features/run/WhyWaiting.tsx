import type { Why } from "../../api/types";
import Markdown from "../../components/Markdown";
import type { More } from "./MoreActions";

interface Props {
  why: Why;
  /** The full wording of the check or the agent, for those who want it. */
  details: string;
  onMore: (what: More) => void;
}

/** Choices whose button is in the menu of the page. Their name here does the same. */
const IN_MENU: Record<string, More> = { "Change the request": "change", "Set limit": "limit", "Stop this run": "stop" };

/** In plain words: why the run waits, and what each button does. */
export default function WhyWaiting({ why, details, onMore }: Props) {
  const choices = (
    <dl className="divide-y divide-rule rounded-xl border border-rule">
      {why.choices.map(({ name, does }) => {
        const more = IN_MENU[name];
        return (
          <div key={name} className="gap-4 px-4 py-2.5 sm:flex">
            <dt className="shrink-0 font-semibold sm:w-44">
              {more ? <button type="button" onClick={() => onMore(more)} className="link text-left">{name}</button> : name}
            </dt>
            <dd className="text-mute">{does}</dd>
          </div>
        );
      })}
    </dl>
  );
  return (
    <div className="space-y-3">
      {!why.routine && <p className="max-w-prose">{why.happened}</p>}
      {why.choices.length > 0 &&
        (why.routine ? (
          <details>
            <summary className="font-semibold text-mute">What each button does</summary>
            <div className="mt-2">{choices}</div>
          </details>
        ) : (
          choices
        ))}
      {details && (
        <details>
          <summary className="font-semibold">The exact words of the check</summary>
          <div className="mt-2">
            <Markdown text={details} />
          </div>
        </details>
      )}
    </div>
  );
}
