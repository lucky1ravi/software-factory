interface Props<T extends string> {
  /** What is chosen here. */
  label: string;
  options: { label: string; value: T }[];
  value: T;
  onPick: (value: T) => void;
}

/** A few short choices side by side. One of them is always on. */
export function Pills<T extends string>({ label, options, value, onPick }: Props<T>) {
  return (
    <div role="group" aria-label={label} className="flex flex-wrap gap-0.5 rounded-lg bg-soft p-0.5">
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          aria-pressed={option.value === value}
          onClick={() => onPick(option.value)}
          className="min-h-8 rounded-md px-3 text-sm font-semibold text-mute transition-colors hover:text-ink aria-pressed:bg-sheet aria-pressed:text-ink aria-pressed:shadow-card pointer-coarse:min-h-10"
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
