import ErrorNote from "./ErrorNote";

interface Props {
  error: Error | null;
}

/** What a page shows until its data is here. */
export default function Loading({ error }: Props) {
  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      {error ? <ErrorNote error={error} /> : <p role="status" className="text-mute">Reading from the factory…</p>}
    </div>
  );
}
