import { useState } from "react";

interface Props {
  /** What this is about, for people who can't see where the field stands. */
  about: string;
  value: string | undefined;
  /** It is a remark about a point, and not another value for it. */
  remark?: boolean;
  onChange: (value: string | undefined) => void;
}

export const LINK = "min-h-6 text-left font-semibold text-primary underline underline-offset-4";

/** Keeps something as it is, until a person wants it different. */
export default function ChangeField({ about, value, remark = false, onChange }: Props) {
  const open = value !== undefined;
  // The focus belongs in the field when a person just asked for it, and never when the
  // field is only drawn again, such as during a search.
  const [asked, setAsked] = useState(false);
  const press = () => {
    setAsked(!open);
    onChange(open ? undefined : "");
  };
  const words = remark
    ? { label: "What should happen", hint: "What should happen?", button: open ? "Take it back" : "Say what should happen" }
    : { label: "What it should be instead", hint: "What should it be?", button: open ? "Keep as it was" : "Change" };
  return (
    <div className="space-y-1">
      {open && (
        <input
          type="text"
          autoFocus={asked}
          value={value}
          aria-label={`${words.label}: ${about}`}
          placeholder={words.hint}
          onChange={(event) => onChange(event.target.value)}
        />
      )}
      {/* One button for both, so the focus stays on it. */}
      <button type="button" className={LINK} aria-label={`${words.button}: ${about}`} onClick={press}>
        {words.button}
      </button>
    </div>
  );
}

/** The same entries with one changed, or taken out. */
export function put(all: Record<string, string>, name: string, value: string | undefined): Record<string, string> {
  const { [name]: _old, ...rest } = all;
  return value === undefined ? rest : { ...rest, [name]: value };
}
