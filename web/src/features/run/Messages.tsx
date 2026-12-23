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

export default function Messages({ id, messages, documents }: Props) {
  if (messages.length === 0) return null;
  const link = inApp(id, documents);
  return (
    <Card title="Messages">
      <ol className="space-y-4">
        {[...messages].reverse().map((message) => (
          <li key={message.id} className={`rounded-xl p-3 ${message.factory ? "bg-soft" : "border border-rule"}`}>
            <p className="mb-1 text-sm text-mute">
              <b>{message.factory ? "Factory" : message.by}</b>, {when(message.at)}
            </p>
            <Markdown text={message.body} inApp={link} />
          </li>
        ))}
      </ol>
    </Card>
  );
}
