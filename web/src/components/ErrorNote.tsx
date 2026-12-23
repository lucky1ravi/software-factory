interface Props {
  error: Error | null;
}

export default function ErrorNote({ error }: Props) {
  if (!error) return null;
  return (
    <p role="alert" className="rounded-lg bg-warnsoft px-4 py-3 font-medium text-warn">
      {error.message}
    </p>
  );
}
