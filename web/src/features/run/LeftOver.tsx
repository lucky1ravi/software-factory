/** What the new-request form keeps in this browser tab. See `useDraft`. */
const DRAFT = "new-request";

interface Props {
  left: string[];
  finished: boolean;
  title: string;
  app: string | null;
}

/** Puts the faults into the new-request form. Text that is there already is kept. */
function prefill({ left, title, app }: Props) {
  const wanted = `Please put these right:\n\n${left.map((one) => `- ${one}`).join("\n")}`;
  try {
    const draft = JSON.parse(sessionStorage.getItem(DRAFT) ?? "{}") as Record<string, unknown>;
    const want = typeof draft.want === "string" && draft.want ? `${draft.want}\n\n${wanted}` : wanted;
    sessionStorage.setItem(
      DRAFT,
      JSON.stringify({ ...draft, want, title: draft.title || `Fix what was left: ${title}`, app: draft.app || (app ?? "") }),
    );
  } catch {
    // A browser that keeps nothing opens an empty form.
  }
}

/** More than these are folded away. */
const FEW = 5;

/** Faults that stay in the app, and things that nobody checked. */
export default function LeftOver(props: Props) {
  return (
    <div>
      <details open={props.left.length <= FEW}>
        <summary><h3 className="inline">Known faults and gaps that are still there</h3> <span className="text-mute">{props.left.length}</span></summary>
        <ul className="mt-1 list-disc pl-5">
          {props.left.map((one) => <li key={one}>{one}</li>)}
        </ul>
      </details>
      {props.finished && (
        <a href="#/new" onClick={() => prefill(props)} className="font-semibold underline underline-offset-4">
          Start a request to fix these
        </a>
      )}
    </div>
  );
}
