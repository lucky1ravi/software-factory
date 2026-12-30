import Note from "./Note";

interface Props {
  error: Error | null;
}

export default function ErrorNote({ error }: Props) {
  return error && <Note tone="warn" role="alert"><p className="font-medium">{error.message}</p></Note>;
}
