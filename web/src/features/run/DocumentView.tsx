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
  // The browser offers the page's title as the name of the PDF.
  const print = () => {
    const before = document.title;
    document.title = `${id} ${title}`;
    window.print();
    document.title = before;
  };
  return (
    <Card title={title}>
      <ErrorNote error={file.error} />
      {file.data?.kind === "markdown" && (
        <p className="mb-3 flex flex-wrap gap-x-5 gap-y-1 print:hidden">
          <a href={`/api/runs/${encodeURIComponent(id)}/word?name=${encodeURIComponent(name)}`} download className="underline">
            Download as Word
          </a>
          <button type="button" onClick={print} className="underline">
            Print or save as PDF
          </button>
        </p>
      )}
      {file.data?.control && (
        <table className="mb-4 hidden text-sm print:table">
          <tbody>
            {file.data.control.map(([label, value], row) => (
              <tr key={row}>
                <th scope="row" className="pr-4 text-left align-top font-semibold">{label}</th>
                <td>{value}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {file.data ? content(id, file.data, seen) : !file.error && <p role="status" className="text-mute">Opening…</p>}
    </Card>
  );
}
