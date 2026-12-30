import type { Detail } from "../../api/types";
import Icon, { type IconName } from "../../components/Icon";
import { many } from "../../format";
import { reviewLink } from "../../router";
import { others, placeOf, type Part } from "../review/picked";

const ICONS: Partial<Record<Part, IconName>> = { Numbers: "gauge", Faults: "warning", Details: "rules" };

const ROW = "flex min-h-11 items-center gap-3 px-3.5 py-2 transition-colors hover:bg-chosen";

/** What a gate asks of a person, in short, with the way into each part of the review. */
export default function ReviewStart({ id, detail: { review } }: { id: string; detail: Detail }) {
  const { decisions } = review;
  const rest = others(review);
  return (
    <div className="space-y-4">
      {decisions.length > 0 && (
        <section aria-labelledby="judge">
          <h3 id="judge" className="mb-2">{many(decisions.length, "decision")} {decisions.length === 1 ? "needs" : "need"} your judgement</h3>
          <ol className="divide-y divide-rule overflow-hidden rounded-lg border border-rule">
            {decisions.map((point, at) => (
              <li key={point.title}>
                <a href={reviewLink(id, placeOf(review, "Decide", at))} className={`${ROW} -outline-offset-2`}>
                  <span className="w-4 text-mute tabular-nums" aria-hidden="true">{at + 1}</span>
                  <span className="min-w-0 flex-1 font-medium">{point.title}</span>
                  <Icon name="right" size={18} className="text-mute" />
                </a>
              </li>
            ))}
          </ol>
        </section>
      )}
      {rest.length > 0 && (
        <section aria-labelledby="look-through">
          <h3 id="look-through" className="mb-2">{decisions.length > 0 ? "Also to look through" : "To look through"}</h3>
          <ul className="flex flex-wrap gap-2">
            {rest.map((one) => (
              <li key={one.words}>
                <a href={reviewLink(id, placeOf(review, one.part))} className={`${ROW} rounded-lg border border-rule hover:border-primary`}>
                  <Icon name={ICONS[one.part] ?? "rules"} size={18} className="text-mute" />
                  {one.words}
                </a>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
