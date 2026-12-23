import { useState } from "react";

import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import type { Lesson } from "../../api/types";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import { runLink } from "../../router";
import LessonForm, { type Checks } from "./LessonForm";

interface Props {
  lesson: Lesson;
}

interface Decision extends Checks {
  approve: boolean;
  text: string;
  everywhere: boolean;
  same_as?: string;
}

export default function LessonCard({ lesson }: Props) {
  const [editing, setEditing] = useState(false);
  const send = useSend((decision: Decision) => post(`/api/lessons/${encodeURIComponent(lesson.id)}`, decision));
  const save = (text: string, everywhere: boolean, checks: Checks) =>
    send.mutate({ approve: true, text, everywhere, ...checks });
  const reject = () => send.mutate({ approve: false, text: "", everywhere: false, never: "", always: "" });
  const inUse = lesson.status === "approved";
  const notes = (
    <>
      {lesson.examples > 0 && (
        <p className="mb-3 text-mute">A copy of the work you liked is kept, and shown to the agent on the same app.</p>
      )}
      {inUse && lesson.kind === "avoid" && lesson.test === "ready" && (
        <p className="mb-3 text-mute">Not tested yet. “Test lessons” under Actions on GitHub tries it on the same mistake.</p>
      )}
      {inUse && lesson.kind === "avoid" && lesson.test === "passed" && <p className="mb-3 text-mute">Tested: the mistake did not come back.</p>}
      {inUse && lesson.kind === "avoid" && lesson.test === "failed" && (
        <p className="mb-3 font-semibold">Tested: the mistake came back. Make the rule clearer. {lesson.test_note}</p>
      )}
      {inUse && lesson.kind === "avoid" && lesson.test === "" && (
        <p className="mb-3 text-mute">No test can replay this one, so only its words are checked.</p>
      )}
      {lesson.doubts.map((doubt) => (
        <p key={doubt} className="mb-3 font-semibold">{doubt}</p>
      ))}
    </>
  );
  return (
    <Card title={`${lesson.id}: ${lesson.agent_title}`}>
      <p className="mb-3 text-mute">
        {lesson.kind === "keep" ? "Something to keep doing" : "A mistake not to repeat"}, for {lesson.where}. From{" "}
        <a href={runLink(lesson.run_id)} className="underline">{lesson.run_id}</a>, by {lesson.by}.
      </p>
      {lesson.repeats > 0 && lesson.kind === "avoid" && (
        <p className="mb-3 font-semibold">
          It happened again {lesson.repeats === 1 ? "once" : `${lesson.repeats} times`}. Make the rule clearer.
        </p>
      )}
      {lesson.status === "waiting" && lesson.like && (
        <div className="mb-3 space-y-2">
          <p className="font-semibold">It looks like {lesson.like}: “{lesson.like_text}”</p>
          <Button
            look="plain"
            disabled={send.isPending}
            onClick={() => send.mutate({ approve: true, text: "", everywhere: false, never: "", always: "", same_as: lesson.like })}
          >
            Same mistake as {lesson.like}
          </Button>
        </div>
      )}
      {lesson.status === "waiting" && notes}
      {lesson.status === "waiting" && <LessonForm lesson={lesson} busy={send.isPending} onSave={save} onReject={reject} />}
      {lesson.status !== "waiting" && (
        <div className="space-y-3">
          {editing ? <LessonForm lesson={lesson} busy={send.isPending} onSave={save} /> : <p>{lesson.text}</p>}
          {notes}
          {!editing && (lesson.never || lesson.always) && (
            <p className="text-mute">
              A program checks: {lesson.never && `never “${lesson.never}”`} {lesson.always && `always “${lesson.always}”`}
            </p>
          )}
          <div className="flex flex-wrap gap-3">
            {inUse && (
              <>
                <Button look="plain" onClick={() => setEditing(!editing)}>{editing ? "Cancel" : "Change"}</Button>
                <Button look="plain" disabled={send.isPending} onClick={reject}>Stop using it</Button>
                {lesson.doubts.some((doubt) => doubt.includes("months ago")) && (
                  <Button look="plain" disabled={send.isPending} onClick={() => save(lesson.text, false, { never: lesson.never, always: lesson.always })}>Still right</Button>
                )}
              </>
            )}
            {!inUse && (
              <Button look="plain" disabled={send.isPending} onClick={() => save(lesson.text, false, { never: lesson.never, always: lesson.always })}>Use it after all</Button>
            )}
          </div>
        </div>
      )}
      <ErrorNote error={send.error} />
      {send.isSuccess && <p role="status" className="mt-3">Sent. The factory picks it up in a minute.</p>}
    </Card>
  );
}
