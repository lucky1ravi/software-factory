import { useState } from "react";

import type { Decision } from "../../api/types";
import Button from "../../components/Button";

interface Props {
  canStop: boolean;
  canLimit: boolean;
  canChange: boolean;
  limit: number;
  disabled: boolean;
  onSend: (decision: Omit<Decision, "seen">) => void;
}

/** Things that are needed now and then, kept out of the way. */
export default function MoreActions({ canStop, canLimit, canChange, limit, disabled, onSend }: Props) {
  const [amount, setAmount] = useState("");
  const [wish, setWish] = useState("");
  if (!canStop && !canLimit && !canChange) return null;
  return (
    <details className="border-t border-rule pt-3">
      <summary className="font-semibold">Change what you want, stop the run or change its money limit</summary>
      {canChange && (
        <form
          className="mt-3 space-y-2"
          onSubmit={(event) => {
            event.preventDefault();
            onSend({ command: "change", text: wish });
          }}
        >
          <label className="block font-semibold">
            What do you want different now?
            <textarea rows={3} required maxLength={20000} value={wish} onChange={(e) => setWish(e.target.value)} className="mt-1 font-normal" />
          </label>
          <p className="text-mute">The requirements change first. Everything after them is done again, and every gate asks again.</p>
          <Button type="submit" look="plain" disabled={disabled}>Change the request</Button>
        </form>
      )}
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
