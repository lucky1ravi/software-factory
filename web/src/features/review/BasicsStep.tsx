import type { Basic, BasicAsk, Review } from "../../api/types";
import Tag, { type Tone } from "../../components/Tag";
import { many } from "../../format";
import Title from "../flow/Title";
import { sentenceOf, standOf } from "./picked";

interface Props {
  review: Review;
  /** Where one of the questions is asked. */
  linkTo: (ask: number) => string;
}

/** A word or two for how a feature stands, and how much it stands out. */
const STATES: Record<Basic["state"], [string, Tone]> = {
  built: ["Built in", "ok"],
  decided: ["You decided", "info"],
  later: ["Left for later", "quiet"],
  unfit: ["Doesn't fit", "quiet"],
  out: ["You took it out", "info"],
  open: ["Not dealt with", "warn"],
};

/** The same for a feature that a person is asked about. */
const ASKED: Record<BasicAsk["why"], string> = {
  assumed: "Assumed",
  doubted: "Reviewer doubts it",
  open: "Not dealt with",
};

/** The features of one area, in the order of the list. */
function byArea(points: Basic[]): { title: string; points: Basic[] }[] {
  const areas: { title: string; points: Basic[] }[] = [];
  for (const point of points) {
    const last = areas.at(-1);
    if (last?.title === point.area) last.points.push(point);
    else areas.push({ title: point.area, points: [point] });
  }
  return areas;
}

/** What every product like this one has, at a glance: one sentence, and each area to open. */
export default function BasicsStep({ review, linkTo }: Props) {
  const basics = review.basics!;
  const asks = basics.asks.length;
  const title = asks > 0 ? `Standard features: ${asks} ${asks === 1 ? "needs" : "need"} a word from you` : "Standard features: nothing needs you";
  // What is said about the product decides the rest, so it comes first.
  const areas = [{ title: "About the product itself", points: basics.product }, ...byArea(basics.points)].filter((area) => area.points.length > 0);
  const row = (point: Basic, aboutProduct: boolean) => {
    const why = basics.asks[point.ask]?.why;
    let [state, tone] = STATES[point.state];
    // A feature that is simply built in needs no more words. A question does: the requirement that answers it.
    let detail = point.state === "built" ? standOf(point).replace(/^Built in:? ?/, "") : point.words;
    if (aboutProduct) {
      // "Yes" or "No" is the whole answer there. More words than that stand under the question.
      const short = point.words.match(/^\w+/)?.[0] ?? point.words;
      [state, tone, detail] = [short, "quiet", point.words === short ? "" : point.words];
    }
    if (why) {
      // What is assumed is the guess itself. Anything else is shown as it stands now.
      if (why !== "assumed" && !aboutProduct) detail = standOf(point);
      [state, tone] = [aboutProduct ? `${ASKED[why]}: ${state}` : ASKED[why], why === "open" ? "warn" : "attnsoft"];
    }
    return (
      <li key={point.name} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 px-3 py-2.5">
        <div className="min-w-0 flex-1 basis-72">
          <p className="font-medium">{point.name}</p>
          {detail && <p className="text-sm text-mute first-letter:uppercase">{detail}</p>}
        </div>
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
          {why && <a href={linkTo(point.ask)} className="link text-sm font-semibold">Answer it<span className="sr-only">: {point.name}</span></a>}
          <Tag tone={tone}>{state}</Tag>
        </div>
      </li>
    );
  };
  return (
    <>
      <Title about={sentenceOf(basics)}>{title}</Title>
      <div className="one-by-one space-y-2.5">
        {areas.map((area) => {
          const asked = area.points.filter((point) => point.ask >= 0).length;
          return (
            <details key={area.title} className="rounded-xl border border-rule bg-sheet">
              <summary className="flex items-baseline gap-2 px-4 py-3 hover:text-primary">
                <span className="min-w-0 flex-1">
                  <h2 className="inline text-base">{area.title}</h2>
                  <span className="ml-2 font-normal text-mute tabular-nums">{area.points.length}</span>
                </span>
                {asked > 0 && <Tag tone="attnsoft">{many(asked, "needs you", "need you")}</Tag>}
              </summary>
              <ul className="divide-y divide-rule border-t border-rule px-1 sm:px-3">{area.points.map((point) => row(point, area.points === basics.product))}</ul>
            </details>
          );
        })}
      </div>
    </>
  );
}
