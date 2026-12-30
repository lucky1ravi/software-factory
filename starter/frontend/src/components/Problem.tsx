interface Props {
  error: Error | null;
  /** For something that couldn't be loaded. A form has its own button. */
  onRetry?: () => void;
}

/** Says what went wrong, and reads it out to people who use a screen reader. */
export function Problem({ error, onRetry }: Props) {
  if (!error) {
    return null;
  }
  return (
    <div role="alert" className="flex flex-wrap items-center gap-x-4 gap-y-2 text-danger">
      <p>{error.message}</p>
      {onRetry && (
        <button type="button" onClick={onRetry} className="min-h-11 font-medium underline">
          Try again
        </button>
      )}
    </div>
  );
}
