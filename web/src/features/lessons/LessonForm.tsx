import { useState } from "react";

import type { Lesson } from "../../api/types";
import Button from "../../components/Button";

export interface Checks {
  never: string;
  always: string;
}

interface Props {
  lesson: Lesson;
  busy: boolean;
  onSave: (text: string, everywhere: boolean, checks: Checks) => void;
  onReject?: () => void;
}

export default function LessonForm({ lesson, busy, onSave, onReject }: Props) {
  const [text, setText] = useState(lesson.text);
  const [everywhere, setEverywhere] = useState(false);
  const [never, setNever] = useState(lesson.never);
  const [always, setAlways] = useState(lesson.always);
  // A client's words must not reach another client's work as they are.
  const rewrite = lesson.client && (everywhere || lesson.everywhere) && text.trim() === lesson.said.trim();
  return (
    <div className="space-y-3">
      <label className="block font-semibold">
        What the agent will read
        <textarea rows={3} maxLength={600} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
      </label>
      {text !== lesson.said && <p className="text-mute">What was said: {lesson.said}</p>}
      <fieldset className="space-y-2">
        <legend className="font-semibold">
          Let a program check it too <span className="font-normal text-mute">You can leave both empty.</span>
        </legend>
        <label className="block">
          The agent’s work must never contain
          <input maxLength={120} value={never} onChange={(e) => setNever(e.target.value)} />
        </label>
        <label className="block">
          The agent’s work must always contain
          <input maxLength={120} value={always} onChange={(e) => setAlways(e.target.value)} />
        </label>
      </fieldset>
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
        <Button look="yours" disabled={busy || !text.trim() || rewrite} onClick={() => onSave(text, everywhere, { never, always })}>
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
