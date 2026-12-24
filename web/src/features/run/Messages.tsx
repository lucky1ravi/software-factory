import type { Message, RunDocument } from "../../api/types";
import Card from "../../components/Card";
import Markdown from "../../components/Markdown";
import { when } from "../../format";
import { inApp } from "./inApp";

interface Props {
  id: string;
  messages: Message[];
  documents: RunDocument[];
}

/** How many of the newest messages show at once. A long run has dozens. */
const SHOWN = 3;

export default function Messages({ id, messages, documents }: Props) {
  if (messages.length === 0) return null;
  const link = inApp(id, documents);
  const newestFirst = [...messages].reverse();
  const earlier = newestFirst.slice(SHOWN);
  const list = (some: Message[]) => (
    <ol className="space-y-4">
      {some.map((message) => (
        <li key={message.id} className={`rounded-xl p-3 ${message.factory ? "bg-soft" : "border border-rule"}`}>
          <p className="mb-1 text-sm text-mute">
            <b>{message.factory ? "Factory" : message.by}</b>, {when(message.at)}
          </p>
          <Markdown text={message.body} inApp={link} />
        </li>
      ))}
    </ol>
  );
  return (
    <Card title="Messages">
      {list(newestFirst.slice(0, SHOWN))}
      {earlier.length > 0 && (
        <details className="mt-4">
          <summary className="font-semibold text-mute">
            {earlier.length === 1 ? "1 earlier message" : `${earlier.length} earlier messages`}
          </summary>
          <div className="mt-3">{list(earlier)}</div>
        </details>
      )}
    </Card>
  );
}
