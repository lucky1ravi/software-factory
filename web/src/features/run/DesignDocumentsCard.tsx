import { useDecide } from "../../api/queries";
import type { Detail } from "../../api/types";
import Button, { BUTTON, LOOKS } from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Icon from "../../components/Icon";
import { runLink } from "../../router";

const TITLE = "Design documents";

/** The four documents for a client, to read here or as Word files. An older request can still get them. */
export default function DesignDocumentsCard({ detail, busy }: { detail: Detail; busy: boolean }) {
  const { summary, seen, actions } = detail;
  const decide = useDecide(summary);
  const from = `/api/runs/${encodeURIComponent(summary.id)}`;
  const documents = detail.documents.filter((doc) => doc.name.startsWith("documents/"));
  if (documents.length > 0) {
    return (
      <Card
        title={TITLE}
        about="Written for the client, as Word files with a cover, contents, drawings and a place to sign."
        tools={
          <a href={`${from}/design-documents`} download className={`${BUTTON} ${LOOKS.plain}`}>
            <Icon name="download" size={18} /> Download all as Word
          </a>
        }
      >
        <ul className="grid gap-x-6 @2xl/main:grid-cols-2">
          {documents.map((doc) => (
            <li key={doc.name} className="flex min-h-11 items-center justify-between gap-3 border-t border-rule">
              <a href={runLink(summary.id, doc.name)} className="link">{doc.title}</a>
              <a href={`${from}/word?name=${encodeURIComponent(doc.name)}`} download aria-label={`Download ${doc.title} as Word`} className={`${BUTTON} ${LOOKS.quiet}`}>
                <Icon name="download" size={18} /> Word
              </a>
            </li>
          ))}
        </ul>
      </Card>
    );
  }
  if (!actions.documents) return null;
  const sent = decide.isSuccess && <p role="status">Sent. The factory begins in about a minute, and the documents appear here.</p>;
  const answer = decide.error ? <ErrorNote error={decide.error} /> : sent;
  return (
    <Card
      title={TITLE}
      about="This request has none yet. The Design Writer can write all four from its design. Nothing that is built or approved changes."
      tools={
        !decide.isSuccess && (
          <Button look="plain" disabled={busy || decide.isPending} onClick={() => decide.mutate({ command: "documents", seen })}>
            <Icon name="document" size={18} /> Write the documents
          </Button>
        )
      }
    >
      {answer}
    </Card>
  );
}
