import { useState } from "react";

import type { Decision } from "../../api/types";
import Button from "../../components/Button";

interface Props {
  canStop: boolean;
  canLimit: boolean;
  limit: number;
  disabled: boolean;
  onSend: (decision: Omit<Decision, "seen">) => void;
}

/** Things that are needed now and then, kept out of the way. */
export default function MoreActions({ canStop, canLimit, limit, disabled, onSend }: Props) {
  const [amount, setAmount] = useState("");
  if (!canStop && !canLimit) return null;
  return (
    <details className="border-t border-rule pt-3">
      <summary className="font-semibold">Stop the run or change its money limit</summary>
      <div className="mt-3 flex flex-wrap items-end justify-between gap-4">
        {canLimit && (
          <form
            className="flex items-end gap-2"
            onSubmit={(event) => {
              event.preventDefault();
              onSend({ command: "limit", text: amount });
            }}
          >
            <label className="font-semibold">
              New limit in US$
              <input type="number" min={1} step={1} required value={amount} placeholder={String(limit)} onChange={(e) => setAmount(e.target.value)} className="mt-1 w-36 font-normal" />
            </label>
            <Button type="submit" look="plain" disabled={disabled}>Set limit</Button>
          </form>
        )}
        {canStop && (
          <Button look="plain" disabled={disabled} onClick={() => onSend({ command: "stop" })}>Stop this run</Button>
        )}
      </div>
    </details>
  );
}
