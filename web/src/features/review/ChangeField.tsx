interface Props {
  /** What this is about, for people who can't see where the field stands. */
  about: string;
  value: string | undefined;
  onChange: (value: string | undefined) => void;
}

export const LINK = "min-h-6 text-left font-semibold text-primary underline underline-offset-4";

/** Keeps something as it is, until a person wants it different. */
export default function ChangeField({ about, value, onChange }: Props) {
  const open = value !== undefined;
  return (
    <div className="space-y-1">
      {open && (
        // The person asked for this field a moment ago, so the focus belongs in it.
        <input
          type="text"
          autoFocus
          value={value}
          aria-label={`What it should be instead: ${about}`}
          placeholder="What should it be?"
          onChange={(event) => onChange(event.target.value)}
        />
      )}
      {/* One button for both, so the focus stays on it. */}
      <button type="button" className={LINK} aria-label={`${open ? "Keep as it was" : "Change"}: ${about}`} onClick={() => onChange(open ? undefined : "")}>
        {open ? "Keep as it was" : "Change"}
      </button>
    </div>
  );
}

/** The same entries with one changed, or taken out. */
export function put(all: Record<string, string>, name: string, value: string | undefined): Record<string, string> {
  const { [name]: _old, ...rest } = all;
  return value === undefined ? rest : { ...rest, [name]: value };
}
