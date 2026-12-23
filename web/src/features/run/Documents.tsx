import type { RunDocument } from "../../api/types";
import Card from "../../components/Card";
import { runLink } from "../../router";

interface Props {
  id: string;
  documents: RunDocument[];
  open: string | null;
}

const MAIN = ["Documents", "Prototype"];

/** Pick what to read. The document itself opens right under this. */
export default function Documents({ id, documents, open }: Props) {
  const groups = [...new Set(documents.map((doc) => doc.group))];
  const list = (group: string) => (
    <ul className="flex flex-wrap gap-2">
      {documents.filter((doc) => doc.group === group).map((doc) => (
        <li key={doc.name}>
          <a
            href={runLink(id, doc.name)}
            aria-current={doc.name === open ? "true" : undefined}
            className="flex items-center gap-2 rounded-lg border-[1.5px] border-rule px-3 py-1 aria-[current=true]:border-ink aria-[current=true]:bg-soft aria-[current=true]:font-semibold"
          >
            {doc.title}
            {doc.new && <span className="size-2 rounded-full bg-pink"><span className="sr-only">New</span></span>}
          </a>
        </li>
      ))}
    </ul>
  );
  return (
    <Card title="Documents">
      <div className="space-y-3">
        {groups.filter((group) => MAIN.includes(group)).map((group) => (
          <div key={group}>{list(group)}</div>
        ))}
        {groups.filter((group) => !MAIN.includes(group)).map((group) => (
          <details key={group}>
            <summary className="font-semibold text-mute">{group}</summary>
            <div className="mt-2">{list(group)}</div>
          </details>
        ))}
      </div>
    </Card>
  );
}
