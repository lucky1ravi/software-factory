import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import Button from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import Note from "../../components/Note";
import Sure from "../../components/Sure";

interface Props {
  stoppedBy: string | null;
  why: string | null;
}

/** The brake for everything, and the way to go on after it. */
export default function StopAll({ stoppedBy, why }: Props) {
  const stop = useSend((reason: string) => post("/api/stop-all", { reason }));
  const resume = useSend((_: null) => post("/api/resume-all"));
  const sent = stop.isSuccess || resume.isSuccess;
  return (
    <div className="space-y-2">
      {stoppedBy ? (
        <Note tone="warn" role="alert">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="font-semibold">{stoppedBy} stopped the whole factory. {why}</p>
            <Button disabled={resume.isPending} onClick={() => resume.mutate(null)}>Start everything again</Button>
          </div>
        </Note>
      ) : (
        !sent && (
          <Sure
            icon="stop"
            label="Stop the whole factory"
            then="Then every agent stops, on every run, until somebody starts everything again."
            yes="Yes, stop everything"
            disabled={stop.isPending}
            onYes={() => stop.mutate("Stopped from the app")}
          />
        )
      )}
      {sent && <p role="status">Sent. The factory picks it up in about a minute.</p>}
      <ErrorNote error={stop.error ?? resume.error} />
    </div>
  );
}
