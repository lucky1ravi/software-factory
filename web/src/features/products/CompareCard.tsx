import { useApps } from "../../api/queries";
import { BUTTON, LOOKS } from "../../components/Button";
import Card from "../../components/Card";

/**
 * Fills the New request form with a request to compare an app with the list of what
 * every product has. The person reads it there and sends it, so nothing starts from
 * this card by itself. The factory then writes a report and proposes a module for each
 * gap: nothing is added to the app before the person approves.
 */
export function fillComparison(app: string) {
  const draft = {
    title: `Compare ${app} with the standard`.slice(0, 200),
    want: [
      `Compare "${app}" as it is today with the list of what every product has.`,
      "For each point of the list that counts for this app, say whether the app has it, lacks it, or does it in its own way, and what shows that. Where you can't tell, say what somebody would have to look at.",
      "Plan a small module for what is missing. Don't add or change anything in the app: I read the report first, and decide which modules I want.",
    ].join("\n\n"),
    app,
    plan_first: true,
  };
  try {
    sessionStorage.setItem("new-request", JSON.stringify(draft));
  } catch {
    // A browser that keeps nothing shows an empty form.
  }
}

/** For an app that exists: ask what it lacks of the things that every product has. */
export default function CompareCard({ app }: { app: string }) {
  const apps = useApps();
  // The factory can only read an app whose code it knows.
  if (!apps.data?.some((one) => one.name === app && one.has_code)) return null;
  return (
    <Card title="What every product has">
      <p>
        People expect some things of every product without asking, such as a way back for a forgotten password. The factory can
        compare {app} with its list of them. You get a report that says what is there and what is missing, with a small request
        for each gap.
      </p>
      <p className="mt-1 text-sm text-mute">Nothing in {app} changes until you send one of these requests.</p>
      <p className="mt-3">
        <a href="#/new" onClick={() => fillComparison(app)} className={`${BUTTON} ${LOOKS.plain}`}>
          Compare with the standard<span className="sr-only"> what {app} has</span>
        </a>
      </p>
    </Card>
  );
}
