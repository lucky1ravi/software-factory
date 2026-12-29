import { reviewLink } from "../../router";
import type { Part, Step } from "./picked";

interface Props {
  id: string;
  steps: Step[];
  now: number;
}

/** Where you are in the review. Every part can be opened at any time. */
export default function Parts({ id, steps, now }: Props) {
  const parts = [...new Set(steps.map((step) => step.part))];
  const here = steps[now]!.part;
  const first = (part: Part) => steps.findIndex((step) => step.part === part);
  const share = (part: Part) => {
    const count = steps.filter((step) => step.part === part).length;
    return Math.min(100, Math.max(0, ((now - first(part) + 1) / count) * 100));
  };
  return (
    <nav aria-label="Parts of the review">
      <ol className="flex gap-1.5">
        {parts.map((part) => (
          <li key={part} className="min-w-0 flex-1">
            <a
              href={reviewLink(id, first(part))}
              aria-current={part === here ? "step" : undefined}
              className={`block min-h-9 pt-1 text-sm ${part === here ? "font-semibold" : "text-mute"}`}
            >
              <span aria-hidden="true" className="mb-1.5 block h-1.5 overflow-hidden rounded-full bg-rule">
                <span className="block h-full rounded-full bg-primary transition-[width] duration-300" style={{ width: `${share(part)}%` }} />
              </span>
              <span className={part === here ? "whitespace-nowrap" : "sr-only sm:not-sr-only"}>{part}</span>
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
}
