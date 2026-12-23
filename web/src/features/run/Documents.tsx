import type { RunDocument } from "../../api/types";
import Card from "../../components/Card";
import { runLink } from "../../router";

interface Props {
  id: string;
  documents: RunDocument[];
  open: string | null;
}

export default function Documents({ id, documents, open }: Props) {
  const groups = [...new Set(documents.map((doc) => doc.group))];
  return (
    <Card title="Documents">
      {groups.map((group) => (
        <details key={group} open={group === "Documents" || group === "Prototype"} className="mb-2">
          <summary className="font-semibold text-mute">{group}</summary>
          <ul className="mt-1">
            {documents.filter((doc) => doc.group === group).map((doc) => (
              <li key={doc.name}>
                <a
                  href={runLink(id, doc.name)}
                  aria-current={doc.name === open ? "true" : undefined}
                  className="flex justify-between gap-2 rounded-lg px-2 py-1 hover:bg-soft aria-[current=true]:bg-soft aria-[current=true]:font-semibold"
                >
                  {doc.title}
                  {doc.new && <span className="text-sm font-semibold text-pink">New</span>}
                </a>
              </li>
            ))}
          </ul>
        </details>
      ))}
    </Card>
  );
}
