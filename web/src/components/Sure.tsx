import { useState } from "react";

import Button, { type LOOKS } from "./Button";
import Icon, { type IconName } from "./Icon";

interface Props {
  /** What the button does. */
  label: string;
  /** What happens then, for a second thought. */
  then: string;
  yes: string;
  icon?: IconName;
  look?: keyof typeof LOOKS;
  disabled?: boolean;
  onYes: () => void;
}

/** A button for something that is easy to regret. It asks first. */
export default function Sure({ label, then, yes, icon, look = "plain", disabled, onYes }: Props) {
  const [asked, setAsked] = useState(false);
  return (
    <div className="min-w-0">
      {/* It stays where it is, so the focus stays on it, and a second press takes it back. */}
      <Button look={look} aria-expanded={asked} disabled={disabled} onClick={() => setAsked(!asked)}>
        {icon && <Icon name={icon} size={18} />}
        {label}
      </Button>
      {asked && (
        <div role="alert" className="rise mt-2 max-w-md space-y-2.5 rounded-xl border border-attn/30 bg-attnsoft p-3.5">
          <p>{then}</p>
          <div className="flex flex-wrap gap-2">
            <Button disabled={disabled} onClick={onYes}>{yes}</Button>
            <Button look="quiet" onClick={() => setAsked(false)}>Cancel</Button>
          </div>
        </div>
      )}
    </div>
  );
}
