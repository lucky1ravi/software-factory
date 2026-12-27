import { useApps, useHome, useSend } from "../../api/queries";
import { post } from "../../api/client";

/** For an app made from a starter: ask for the fixes that the starter got later. */
export default function StarterFixes({ app }: { app: string }) {
  const apps = useApps();
  const approver = useHome().data?.me.approver;
  const ask = useSend(() => post("/api/apps/starter-update", { app }));
  if (!approver || !apps.data?.some((one) => one.name === app && one.starter)) return null;
  if (ask.isSuccess) {
    return (
      <p role="status" className="text-sm text-mute">
        Asked for. If the app lacks any, a pull request appears in its repository in a few minutes.
      </p>
    );
  }
  return (
    <p className="text-sm">
      <button type="button" disabled={ask.isPending} onClick={() => ask.mutate(undefined)} className="underline underline-offset-4">
        Get starter fixes<span className="sr-only"> for {app}</span>
      </button>
      {ask.error && <span role="alert" className="ml-2 text-warn">{ask.error.message}</span>}
    </p>
  );
}
