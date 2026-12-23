/** Says what went wrong, and reads it out to people who use a screen reader. */
export function Problem({ error }: { error: Error | null }) {
  if (!error) {
    return null;
  }
  return (
    <p role="alert" className="text-danger">
      {error.message}
    </p>
  );
}
