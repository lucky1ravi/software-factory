import { useState, type ReactNode } from "react";

import type { Actions, Decision } from "../../api/types";
import Button from "../../components/Button";
import Sure from "../../components/Sure";

interface Props {
  gate: string;
  choices: Actions["send_back_to"];
  disabled: boolean;
  /** The way into the review. With one, approving without it asks once more. */
  review?: ReactNode;
  onSend: (decision: Omit<Decision, "seen">) => void;
}

/** The decision at a gate: go on, or send the work back. */
export default function GateForm({ gate, choices, disabled, review, onSend }: Props) {
  const [back, setBack] = useState(false);
  const [text, setText] = useState("");
  const [agent, setAgent] = useState(choices[0]?.agent ?? "");
  const label = `Approve gate ${gate.replace("gate-", "")}`;
  const approve = () => onSend({ command: "approve", gate });
  if (!back) {
    return (
      <div className="flex flex-wrap items-start gap-2.5">
        {review}
        {review ? (
          <Sure label={label} then="Then the work goes on as it is now, without your review." yes="Yes, approve it" disabled={disabled} onYes={approve} />
        ) : (
          <Button disabled={disabled} onClick={approve}>{label}</Button>
        )}
        <Button look="plain" disabled={disabled} onClick={() => setBack(true)}>Send back</Button>
      </div>
    );
  }
  return (
    <form
      className="rise space-y-3 rounded-xl bg-soft p-4"
      onSubmit={(event) => {
        event.preventDefault();
        onSend({ command: "send-back", gate, agent, text });
      }}
    >
      <label className="block font-semibold">
        What should change?
        <textarea required rows={4} autoFocus value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
      </label>
      <label className="block font-semibold">
        Who should change it?
        <select value={agent} onChange={(e) => setAgent(e.target.value)} className="mt-1 font-normal">
          {choices.map((choice) => <option key={choice.agent} value={choice.agent}>{choice.label}</option>)}
        </select>
      </label>
      <div className="flex gap-2.5">
        <Button type="submit" disabled={disabled || !text.trim()}>Send back</Button>
        <Button look="plain" onClick={() => setBack(false)}>Cancel</Button>
      </div>
    </form>
  );
}
