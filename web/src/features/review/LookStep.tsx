import type { Detail } from "../../api/types";
import AppTests from "../run/AppTests";
import Changes, { toRead } from "../run/Changes";
import { isPrototype, newPrototype } from "../run/prototype";
import PrototypeLinks from "../run/PrototypeLinks";
import ScreensCard from "../run/ScreensCard";
import { many, others } from "./picked";
import Title from "./Title";
import WhyAgain from "./WhyAgain";

/** What the rest of the review holds, in one or two sentences. */
function ahead({ review }: Detail): string {
  const count = review.decisions.length;
  const rest = others(review).map((one) => one.words).join(", ").replace(/, ([^,]*)$/, " and $1");
  if (count === 0) return rest && `Then look through ${rest}.`;
  const first = `Then ${many(count, "decision")} ${count === 1 ? "needs" : "need"} your judgement.`;
  return rest ? `${first} After that, look through ${rest}, and change only what is wrong.` : first;
}

/** First see what it is about, then judge it. */
export default function LookStep({ id, detail }: { id: string; detail: Detail }) {
  const { documents, seen, pull, part, app_tests, summary, question } = detail;
  const page = newPrototype(documents);
  const fresh = toRead(documents.filter((doc) => doc.new && !isPrototype(doc)));
  const list = <Changes id={id} seen={seen} documents={fresh} />;
  return (
    <>
      <Title about={ahead(detail)}>{page ? "First, try it" : "First, see what it is about"}</Title>
      <div className="space-y-5">
        <WhyAgain text={question} />
        {page && (
          <div className="space-y-3">
            <p className="max-w-[62ch] text-base">
              This is a prototype that you can click through. Its data is made up, and nothing is saved or sent. Do
              what your users would do most often.
            </p>
            <PrototypeLinks id={id} name={page.name} seen={seen} />
          </div>
        )}
        {/* Without a prototype, the documents are what there is to look at. */}
        {!page && fresh.length > 0 && (
          <section aria-labelledby="to-read" className="space-y-3 rounded-xl border border-rule bg-sheet p-4 sm:p-5">
            <h2 id="to-read">Documents</h2>
            {list}
          </section>
        )}
        {(pull || app_tests) && (
          <div className="space-y-1">
            {pull && (
              <p>
                <a href={pull} target="_blank" rel="noopener noreferrer" className="font-semibold underline underline-offset-4">
                  The change on GitHub <span aria-hidden="true">↗</span><span className="sr-only">(opens in a new tab)</span>
                </a>
              </p>
            )}
            {app_tests && <AppTests {...app_tests} />}
          </div>
        )}
        <ScreensCard id={id} documents={documents} part={part} title={summary.title} seen={seen} />
        {page && fresh.length > 0 && (
          <details className="rounded-xl border border-rule bg-sheet p-4">
            <summary><h2 className="inline text-base">Documents, if you want to read more</h2></summary>
            <div className="mt-3 space-y-3">{list}</div>
          </details>
        )}
      </div>
    </>
  );
}
