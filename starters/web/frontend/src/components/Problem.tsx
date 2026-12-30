import { Action, Note } from "../kit/parts";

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
    <Note
      tone="bad"
      acts={
        onRetry && (
          <Action small icon="again" onClick={onRetry}>
            Try again
          </Action>
        )
      }
    >
      {error.message}
    </Note>
  );
}
