import type { Detail } from "../../api/types";
import Changes from "../run/Changes";
import { isPrototype, newPrototype } from "../run/prototype";
import PrototypeLinks from "../run/PrototypeLinks";
import ScreensCard from "../run/ScreensCard";
import { many, others } from "./picked";
import Title from "./Title";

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
  const { documents, seen, pulls, app_tests } = detail;
  const page = newPrototype(documents);
  const fresh = documents.filter((doc) => doc.new && !isPrototype(doc));
  return (
    <>
      <Title about={ahead(detail)}>{page ? "First, try it" : "First, see what it is about"}</Title>
      <div className="space-y-5">
        {page && (
          <div className="space-y-3">
            <p className="max-w-[62ch] text-base">
              This is a prototype that you can click through. Its data is made up, and nothing is saved or sent. Do
              what your users would do most often.
            </p>
            <PrototypeLinks id={id} name={page.name} seen={seen} />
          </div>
        )}
        {Object.entries(pulls).map(([name, url]) => (
          <p key={name}>
            <a href={url} target="_blank" rel="noopener noreferrer" className="font-semibold underline underline-offset-4">
              Pull request for {name}<span className="sr-only"> (opens in a new tab)</span>
            </a>
          </p>
        ))}
        {app_tests && <p>{app_tests.text}</p>}
        <ScreensCard id={id} documents={documents} seen={seen} />
        {fresh.length > 0 && (
          <details open={!page} className="rounded-xl border border-rule bg-sheet p-4">
            <summary><h2 className="inline text-base">Documents, if you want to read more</h2></summary>
            <div className="mt-3 space-y-3"><Changes id={id} seen={seen} documents={fresh} /></div>
          </details>
        )}
      </div>
    </>
  );
}
