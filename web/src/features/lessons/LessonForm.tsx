import { useState } from "react";

import type { Lesson } from "../../api/types";
import Button from "../../components/Button";

interface Props {
  lesson: Lesson;
  busy: boolean;
  onSave: (text: string, everywhere: boolean) => void;
  onReject?: () => void;
}

export default function LessonForm({ lesson, busy, onSave, onReject }: Props) {
  const [text, setText] = useState(lesson.text);
  const [everywhere, setEverywhere] = useState(false);
  // A client's words must not reach another client's work as they are.
  const rewrite = lesson.client && (everywhere || lesson.everywhere) && text.trim() === lesson.said.trim();
  return (
    <div className="space-y-3">
      <label className="block font-semibold">
        What the agent will read
        <textarea rows={3} maxLength={600} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
      </label>
      {text !== lesson.said && <p className="text-mute">What was said: {lesson.said}</p>}
      {!lesson.everywhere && (
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={everywhere} onChange={(e) => setEverywhere(e.target.checked)} className="w-auto" />
          Use it in every run
        </label>
      )}
      {rewrite && (
        <p role="note">
          This comes from client work. To use it in every run, write it again in general words, without the client's details.
        </p>
      )}
      <div className="flex flex-wrap gap-3">
        <Button look="yours" disabled={busy || !text.trim() || rewrite} onClick={() => onSave(text, everywhere)}>
          {lesson.status === "waiting" ? "Approve" : "Save"}
        </Button>
        {onReject && (
          <Button look="plain" disabled={busy} onClick={onReject}>
            Reject
          </Button>
        )}
      </div>
    </div>
  );
}
