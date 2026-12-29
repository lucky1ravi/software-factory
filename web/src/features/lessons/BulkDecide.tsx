import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";

import { post } from "../../api/client";
import type { Lesson } from "../../api/types";
import Button from "../../components/Button";

/** A client's words must be written again before every run may read them. */
const needsRewrite = (lesson: Lesson) => lesson.client && lesson.everywhere && lesson.text.trim() === lesson.said.trim();

interface Props {
  chosen: Lesson[];
  onSent: (ids: string[]) => void;
}

/** Approve or reject several lessons as they are written. Each is sent by itself. */
export default function BulkDecide({ chosen, onSent }: Props) {
  const client = useQueryClient();
  const [asked, setAsked] = useState<boolean | null>(null);
  const [busy, setBusy] = useState("");
  const [problem, setProblem] = useState("");
  const rewrite = asked ? chosen.filter(needsRewrite) : [];
  const going = asked === null ? chosen : chosen.filter((lesson) => !rewrite.includes(lesson));

  const sendAll = async (approve: boolean) => {
    setProblem("");
    const sent: string[] = [];
    const failed: string[] = [];
    for (const [index, lesson] of going.entries()) {
      setBusy(`Sending ${index + 1} of ${going.length}…`);
      try {
        await post(`/api/lessons/${encodeURIComponent(lesson.id)}`, {
          approve,
          text: approve ? lesson.text : "",
          everywhere: approve && lesson.everywhere,
          never: approve ? lesson.never : "",
          always: approve ? lesson.always : "",
        });
        sent.push(lesson.id);
      } catch (error) {
        failed.push(`${lesson.id}: ${error instanceof Error ? error.message : "not sent"}`);
      }
    }
    setBusy("");
    setAsked(null);
    setProblem(failed.join(" "));
    onSent(sent);
    await client.invalidateQueries();
  };

  if (busy) return <p role="status">{busy}</p>;
  return (
    <div className="flex flex-wrap items-center gap-3">
      {asked === null ? (
        <>
          <strong>{chosen.length} ticked</strong>
          <Button onClick={() => setAsked(true)}>Approve ticked</Button>
          <Button look="plain" onClick={() => setAsked(false)}>Reject ticked</Button>
        </>
      ) : (
        <>
          <strong>
            {asked ? "Approve" : "Reject"} {going.length} {going.length === 1 ? "lesson" : "lessons"}
            {asked ? " as written? Agents will read them." : "?"}
          </strong>
          {rewrite.length > 0 && <span>{rewrite.map((lesson) => lesson.id).join(", ")} must be rewritten first, so it is left out.</span>}
          <Button disabled={going.length === 0} onClick={() => void sendAll(asked)}>Yes</Button>
          <Button look="plain" onClick={() => setAsked(null)}>No</Button>
        </>
      )}
      {problem && <p role="alert" className="w-full text-warn">{problem}</p>}
    </div>
  );
}
