import { useState } from "react";

import type { Actions, Decision } from "../../api/types";
import Button from "../../components/Button";

interface Props {
  gate: string;
  choices: Actions["send_back_to"];
  disabled: boolean;
  /** There is a review to go through first, so approving isn't the main thing to do. */
  quiet: boolean;
  onSend: (decision: Omit<Decision, "seen">) => void;
}

export default function GateForm({ gate, choices, disabled, quiet, onSend }: Props) {
  const [back, setBack] = useState(false);
  const [text, setText] = useState("");
  const [agent, setAgent] = useState(choices[0]?.agent ?? "");
  const number = gate.replace("gate-", "");
  if (!back) {
    return (
      <div className="flex flex-wrap gap-3">
        <Button look={quiet ? "plain" : "main"} disabled={disabled} onClick={() => onSend({ command: "approve", gate })}>
          Approve gate {number}
        </Button>
        <Button look="plain" disabled={disabled} onClick={() => setBack(true)}>Send back</Button>
      </div>
    );
  }
  return (
    <form
      className="w-full space-y-3 rounded-md bg-soft p-3"
      onSubmit={(event) => {
        event.preventDefault();
        onSend({ command: "send-back", gate, agent, text });
      }}
    >
      <label className="block font-semibold">
        What should change?
        <textarea required rows={4} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
      </label>
      <label className="block font-semibold">
        Who should change it?
        <select value={agent} onChange={(e) => setAgent(e.target.value)} className="mt-1 font-normal">
          {choices.map((choice) => <option key={choice.agent} value={choice.agent}>{choice.label}</option>)}
        </select>
      </label>
      <div className="flex gap-3">
        <Button type="submit" disabled={disabled || !text.trim()}>Send back</Button>
        <Button look="plain" onClick={() => setBack(false)}>Cancel</Button>
      </div>
    </form>
  );
}
