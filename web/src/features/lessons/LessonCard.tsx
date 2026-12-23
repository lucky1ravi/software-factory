import { useState } from "react";

import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import type { Lesson } from "../../api/types";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import { runLink } from "../../router";

interface Props {
  lesson: Lesson;
}

export default function LessonCard({ lesson }: Props) {
  const [text, setText] = useState(lesson.text);
  const [everywhere, setEverywhere] = useState(false);
  const send = useSend((approve: boolean) =>
    post(`/api/lessons/${encodeURIComponent(lesson.id)}`, { approve, text, everywhere }),
  );
  const waiting = lesson.status === "waiting";
  return (
    <Card title={`${lesson.id}: ${lesson.agent_title}`}>
      <p className="mb-3 text-mute">
        {lesson.kind === "keep" ? "Something to keep doing" : "A mistake not to repeat"}, for{" "}
        {lesson.app ? `the app ${lesson.app}` : "every app"}. From{" "}
        <a href={runLink(lesson.run_id)} className="underline">{lesson.run_id}</a>, by {lesson.by}.
      </p>
      {waiting ? (
        <div className="space-y-3">
          <label className="block font-semibold">
            What the agent will read
            <textarea rows={3} maxLength={600} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
          </label>
          {text !== lesson.said && <p className="text-mute">What was said: {lesson.said}</p>}
          {lesson.app && (
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={everywhere} onChange={(e) => setEverywhere(e.target.checked)} className="w-auto" />
              Use it for every app
            </label>
          )}
          <div className="flex flex-wrap gap-3">
            <Button look="yours" disabled={send.isPending || !text.trim()} onClick={() => send.mutate(true)}>Approve</Button>
            <Button look="plain" disabled={send.isPending} onClick={() => send.mutate(false)}>Reject</Button>
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          <p>{lesson.text}</p>
          <Button look="plain" disabled={send.isPending} onClick={() => send.mutate(false)}>Stop using it</Button>
        </div>
      )}
      <ErrorNote error={send.error} />
      {send.isSuccess && <p role="status" className="mt-3">Sent. The factory picks it up in a minute.</p>}
    </Card>
  );
}
