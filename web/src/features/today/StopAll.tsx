import { useState } from "react";

import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import Button from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";

interface Props {
  stoppedBy: string | null;
  why: string | null;
}

export default function StopAll({ stoppedBy, why }: Props) {
  const [asking, setAsking] = useState(false);
  const stop = useSend((reason: string) => post("/api/stop-all", { reason }));
  const resume = useSend((_: null) => post("/api/resume-all"));
  const sent = stop.isSuccess || resume.isSuccess;
  return (
    <div className="space-y-2">
      {stoppedBy ? (
        <div className="flex flex-wrap items-center gap-3 rounded-2xl bg-warnsoft p-4 text-warn">
          <p className="flex-1 font-semibold">
            {stoppedBy} stopped the whole factory. {why}
          </p>
          <Button disabled={resume.isPending} onClick={() => resume.mutate(null)}>Start everything again</Button>
        </div>
      ) : asking ? (
        <div className="flex flex-wrap items-center gap-3 rounded-2xl bg-sheet p-4">
          <p className="flex-1 font-semibold">Stop every agent on every run?</p>
          <Button look="yours" disabled={stop.isPending} onClick={() => stop.mutate("Stopped from the app", { onSuccess: () => setAsking(false) })}>
            Yes, stop everything
          </Button>
          <Button look="plain" onClick={() => setAsking(false)}>Keep running</Button>
        </div>
      ) : (
        <p className="text-right">
          <Button look="plain" onClick={() => setAsking(true)}>Stop the whole factory</Button>
        </p>
      )}
      {sent && <p role="status">Sent. The factory picks it up in about a minute.</p>}
      <ErrorNote error={stop.error ?? resume.error} />
    </div>
  );
}
