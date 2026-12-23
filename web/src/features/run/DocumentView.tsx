import { useRunFile } from "../../api/queries";
import type { RunDocument, RunFile } from "../../api/types";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Markdown from "../../components/Markdown";
import PrototypeFrame from "./PrototypeFrame";

interface Props {
  id: string;
  name: string;
  documents: RunDocument[];
  seen: string;
}

function content(id: string, file: RunFile, seen: string) {
  switch (file.kind) {
    case "markdown":
      // The card has the title already.
      return <Markdown text={file.content.replace(/^\s*# .*\n/, "")} />;
    case "page":
      return <PrototypeFrame id={id} name={file.name} seen={seen} />;
    case "image":
      return <img src={file.content} alt={file.name} className="max-w-full" />;
    default:
      return <pre className="max-h-[70vh] overflow-auto rounded-lg bg-soft p-4 text-sm">{file.content}</pre>;
  }
}

export default function DocumentView({ id, name, documents, seen }: Props) {
  const file = useRunFile(id, name, seen);
  const title = documents.find((doc) => doc.name === name)?.title ?? name;
  return (
    <Card title={title}>
      <ErrorNote error={file.error} />
      {file.data?.kind === "markdown" && (
        <p className="mb-3">
          <a href={`/api/runs/${encodeURIComponent(id)}/word?name=${encodeURIComponent(name)}`} download className="underline">
            Download as Word
          </a>
        </p>
      )}
      {file.data ? content(id, file.data, seen) : !file.error && <p role="status" className="text-mute">Opening…</p>}
    </Card>
  );
}
