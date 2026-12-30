import { useMutation } from "@tanstack/react-query";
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
  const run = useMutation({ mutationFn: onAct, onSuccess: onDone });
  const leave = () => {
    if (!run.isPending) {
      onClose();
    }
  };
  return (
    <Over
      title={title}
      onClose={leave}
      foot={
        <>
          <Action onClick={leave} disabled={run.isPending}>
            Cancel
          </Action>
          <Action look={danger ? "danger" : "main"} onClick={() => run.mutate()} disabled={run.isPending}>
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
      {run.error && <Note tone="bad">{run.error.message}</Note>}
    </Over>
  );
}
