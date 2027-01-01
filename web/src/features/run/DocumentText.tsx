import { useRunFile } from "../../api/queries";
import type { RunFile } from "../../api/types";
import ErrorNote from "../../components/ErrorNote";
import Markdown from "../../components/Markdown";
import PrototypeLinks from "./PrototypeLinks";

interface Props {
  id: string;
  name: string;
  seen: string;
}

function content(id: string, file: RunFile, seen: string) {
  switch (file.kind) {
    case "markdown":
      // Its title stands over it already.
      return <Markdown text={file.content.replace(/^\s*# .*\n/, "")} pictures={file.pictures} />;
    case "page":
      return (
        <div className="space-y-3">
          <p className="text-mute">The prototype opens in its own tab, at full size.</p>
          <PrototypeLinks id={id} name={file.name} seen={seen} />
        </div>
      );
    case "image":
      return <img src={file.content} alt={file.name} className="max-w-full rounded-lg border border-rule" />;
    default:
      return <pre className="overflow-x-auto rounded-xl bg-soft p-4 text-sm">{file.content}</pre>;
  }
}

/** What is in a file, shown as its kind needs it. */
export default function DocumentText({ id, name, seen }: Props) {
  const file = useRunFile(id, name, seen);
  if (!file.data) return file.error ? <ErrorNote error={file.error} /> : <p role="status" className="text-mute">Opening…</p>;
  return (
    <>
      {file.data.control && (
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
      {content(id, file.data, seen)}
    </>
  );
}
