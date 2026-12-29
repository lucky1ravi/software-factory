import { useState } from "react";

import { useKnownMistakes, useLessons } from "../../api/queries";
import type { Lesson } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import KnownMistakes from "./KnownMistakes";
import LessonCard from "./LessonCard";

const card = (lesson: Lesson) => (
  <LessonCard key={`${lesson.id} ${lesson.status} ${lesson.text}`} lesson={lesson} />
);

export default function LessonsPage() {
  const lessons = useLessons();
  const known = useKnownMistakes().data ?? [];
  const [agent, setAgent] = useState("");
  const [words, setWords] = useState("");
  if (!lessons.data) return <Loading error={lessons.error} />;
  const all = lessons.data;
  const agents = new Map([
    ...known.flatMap((one) => one.agents.map((a) => [a.name, a.title] as const)),
    ...all.map((one) => [one.agent, one.agent_title] as const),
  ]);
  const wanted = words.trim().toLowerCase();
  const shown = all.filter(
    (one) =>
      (!agent || one.agent === agent) &&
      (!wanted || `${one.id} ${one.text} ${one.said} ${one.where}`.toLowerCase().includes(wanted)),
  );
  const shownKnown = known.filter(
    (one) =>
      (!agent || one.agents.some((a) => a.name === agent)) &&
      (!wanted || `${one.id} ${one.rule} ${one.source}`.toLowerCase().includes(wanted)),
  );
  const inUse = shown.filter((one) => one.status !== "rejected");
  const rejected = shown.filter((one) => one.status === "rejected");
  const waiting = all.filter((one) => one.status === "waiting").length;
  return (
    <>
      <Band
        title={waiting ? `${waiting} ${waiting === 1 ? "lesson waits" : "lessons wait"} for you` : "No lesson waits for you"}
        note="Agents read a lesson from you only after you approve it. They also read the known mistakes below."
      />
      <Body>
        {all.length === 0 && (
          <Card>
            <p>Lessons appear here when you send work back, answer a question, or use "Teach the agents" on a run.</p>
          </Card>
        )}
        {(all.length > 1 || known.length > 0) && (
          <Card>
            <div className="flex flex-wrap gap-4">
              <label className="min-w-48 flex-1 font-semibold">
                Agent
                <select value={agent} onChange={(e) => setAgent(e.target.value)} className="mt-1 font-normal">
                  <option value="">All agents</option>
                  {[...agents].map(([name, title]) => (
                    <option key={name} value={name}>{title}</option>
                  ))}
                </select>
              </label>
              <label className="min-w-48 flex-1 font-semibold">
                Search
                <input type="search" value={words} onChange={(e) => setWords(e.target.value)} className="mt-1 font-normal" />
              </label>
            </div>
          </Card>
        )}
        {all.length > 0 && shown.length === 0 && shownKnown.length === 0 && (
          <Card>
            <p>No lesson matches.</p>
          </Card>
        )}
        <div className="grid items-start gap-5 xl:grid-cols-2">{inUse.map(card)}</div>
        {rejected.length > 0 && (
          <details>
            <summary className="cursor-pointer py-2 font-semibold">Rejected lessons ({rejected.length})</summary>
            <div className="mt-3 grid items-start gap-4 xl:grid-cols-2">{rejected.map(card)}</div>
          </details>
        )}
        <KnownMistakes mistakes={shownKnown} />
      </Body>
    </>
  );
}
