import { useState } from "react";
import { Over } from "./Kit";
import { Action, Note } from "./parts";

interface Props {
  title: string;
  /** What will happen, one line each. */
  says: string[];
  /** The verb of the action, such as "Switch off". Never only "Yes" or "OK". */
  act: string;
  danger?: boolean;
  onAct: () => Promise<unknown>;
  onDone: () => void;
  onClose: () => void;
}

/** Asks before something that people can't easily take back. */
export function Confirm({ title, says, act, danger, onAct, onDone, onClose }: Props) {
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const run = async () => {
    setBusy(true);
    setProblem("");
    try {
      await onAct();
      onDone();
    } catch (error) {
      setProblem(error instanceof Error ? error.message : String(error));
      setBusy(false);
    }
  };
  const leave = () => {
    if (!busy) {
      onClose();
    }
  };
  return (
    <Over
      title={title}
      onClose={leave}
      foot={
        <>
          <Action onClick={leave} disabled={busy}>
            Cancel
          </Action>
          <Action look={danger ? "danger" : "main"} onClick={() => void run()} disabled={busy}>
            {act}
          </Action>
        </>
      }
    >
      <ul className="k-says">
        {says.map((line) => (
          <li key={line}>{line}</li>
        ))}
      </ul>
      {problem && <Note tone="bad">{problem}</Note>}
    </Over>
  );
}
