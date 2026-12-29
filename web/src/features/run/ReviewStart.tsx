import type { Detail } from "../../api/types";
import { BUTTON, LOOKS } from "../../components/Button";
import { reviewLink } from "../../router";
import { many, others, stepsOf } from "../review/picked";
import { isStarted } from "../review/usePicked";

const LINK = "font-semibold underline underline-offset-4";

/** What a gate asks of a person, in short, with the way to the review. */
export default function ReviewStart({ id, detail }: { id: string; detail: Detail }) {
  const { review, summary } = detail;
  const { decisions } = review;
  const steps = stepsOf(review);
  const link = (part: string, at = 0) => reviewLink(id, steps.findIndex((step) => step.part === part && step.at === at));
  const rest = others(review);
  return (
    <div className="space-y-3 rounded-lg bg-soft p-4">
      {decisions.length > 0 && (
        <div>
          <h3>{many(decisions.length, "decision")} {decisions.length === 1 ? "needs" : "need"} your judgement</h3>
          <ol className="mt-1 list-decimal space-y-0.5 pl-5">
            {decisions.map((point, at) => (
              <li key={point.title}><a href={link("Decide", at)} className="underline underline-offset-4">{point.title}</a></li>
            ))}
          </ol>
        </div>
      )}
      {rest.length > 0 && (
        <p>
          {decisions.length > 0 ? "Also to look through: " : "To look through: "}
          {rest.map((one, place) => (
            <span key={one.words}>
              {place > 0 && (place === rest.length - 1 ? " and " : ", ")}
              <a href={link(one.part)} className={LINK}>{one.words}</a>
            </span>
          ))}
          .
        </p>
      )}
      <a href={reviewLink(id)} className={`${BUTTON} ${LOOKS.main}`}>
        {isStarted(id, summary.since ?? "") ? "Go on with the review" : "Start the review"}
      </a>
    </div>
  );
}
