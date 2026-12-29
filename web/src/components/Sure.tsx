import { useState } from "react";

import Button from "./Button";

interface Props {
  /** What the button does. */
  label: string;
  /** What happens then, for a second thought. */
  then: string;
  yes: string;
  disabled?: boolean;
  onYes: () => void;
}

/** A button for something that is easy to regret. It asks first. */
export default function Sure({ label, then, yes, disabled, onYes }: Props) {
  const [asked, setAsked] = useState(false);
  return (
    <div>
      {/* It stays where it is, so the focus stays on it, and a second press takes it back. */}
      <Button look="plain" aria-expanded={asked} disabled={disabled} onClick={() => setAsked(!asked)}>{label}</Button>
      {asked && (
        <div role="alert" className="mt-3 flex flex-wrap items-center gap-3 border-l-4 border-l-attn pl-3">
          <span>{then}</span>
          <Button look="plain" disabled={disabled} onClick={onYes}>{yes}</Button>
        </div>
      )}
    </div>
  );
}
