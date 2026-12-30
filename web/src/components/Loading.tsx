import ErrorNote from "./ErrorNote";

interface Props {
  error: Error | null;
}

/** What a page shows until its data is here: roughly what will stand there. */
export default function Loading({ error }: Props) {
  return (
    <div className="px-4 py-6 sm:px-6 lg:px-8">
      {error ? (
        <ErrorNote error={error} />
      ) : (
        <div role="status" className="animate-pulse space-y-5">
          <span className="sr-only">Reading from the factory…</span>
          <div className="h-7 w-72 max-w-full rounded-lg bg-rule" />
          <div className="h-24 rounded-xl bg-rule/60" />
          <div className="h-56 rounded-xl bg-rule/60" />
        </div>
      )}
    </div>
  );
}
