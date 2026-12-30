import { useState } from "react";

import { useKnownMistakes, useLessons } from "../../api/queries";
import type { Lesson } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import DataTable, { type Column, type Filter } from "../../components/DataTable";
import Loading from "../../components/Loading";
import Tag from "../../components/Tag";
import BulkDecide from "./BulkDecide";
import KnownMistakes from "./KnownMistakes";
import LessonCard from "./LessonCard";

const STATUS = { waiting: "Waiting for you", approved: "In use", rejected: "Rejected" };
const TONES = { waiting: "attn", approved: "ok", rejected: "quiet" } as const;

const number = (one: Lesson) => Number(one.id.replace(/\D/g, ""));
// Those that wait for you come first, the newest at the top.
const order = (one: Lesson) => (one.status === "waiting" ? 2 : one.status === "approved" ? 1 : 0) * 1e6 + number(one);

const COLUMNS: Column<Lesson>[] = [
  { key: "id", title: "No.", sort: number, text: (one) => one.id, show: (one) => <strong className="font-semibold">{one.id}</strong> },
  {
    key: "text",
    title: "What the agent will read",
    text: (one) => one.text,
    show: (one) => (
      <>
        <span className="block max-w-[100ch] min-w-56">{one.text}</span>
        {one.status === "waiting" && one.like && <span className="block font-semibold">Looks like {one.like}</span>}
        {one.repeats > 0 && one.kind === "avoid" && <span className="block font-semibold">It happened again</span>}
      </>
    ),
  },
  { key: "agent", title: "Agent", sort: (one) => one.agent_title, show: (one) => one.agent_title },
  { key: "where", title: "For", sort: (one) => one.where, show: (one) => one.where },
  { key: "status", title: "State", sort: order, text: (one) => STATUS[one.status], show: (one) => <Tag tone={TONES[one.status]}>{STATUS[one.status]}</Tag> },
];

export default function LessonsPage() {
  const lessons = useLessons();
  const known = useKnownMistakes().data ?? [];
  // Sent decisions stay "waiting" until the factory picks them up.
  const [sent, setSent] = useState<ReadonlySet<string>>(new Set());
  if (!lessons.data) return <Loading error={lessons.error} />;
  const all = lessons.data;
  const waiting = all.filter((one) => one.status === "waiting").length;
  const agents = [...new Map(all.map((one) => [one.agent, one.agent_title] as const))];
  const filters: Filter<Lesson>[] = [
    {
      key: "status",
      label: "State",
      options: Object.entries(STATUS).map(([value, label]) => ({ value, label })),
      match: (one, value) => one.status === value,
    },
    {
      key: "agent",
      label: "Agent",
      options: agents.map(([value, label]) => ({ value, label })),
      match: (one, value) => one.agent === value,
    },
  ];
  return (
    <>
      <Band
        title={waiting ? `${waiting} ${waiting === 1 ? "lesson waits" : "lessons wait"} for you` : "No lesson waits for you"}
        note="Agents read a lesson from you only after you approve it. They also read the known mistakes below."
      />
      <Body>
        {all.length === 0 ? (
          <Card>
            <p>Lessons appear here when you send work back, answer a question, or use "Teach the agents" on a run.</p>
          </Card>
        ) : (
          <DataTable
            name="lessons"
            rows={all}
            columns={COLUMNS}
            id={(one) => one.id}
            words={(one) => `${one.id} ${one.text} ${one.said} ${one.where}`}
            filters={filters}
            start={{ key: "status", down: true }}
            empty="No lessons yet."
            detail={(one) => <LessonCard key={`${one.id} ${one.status} ${one.text}`} lesson={one} />}
            select={{
              can: (one) => one.status === "waiting" && !sent.has(one.id),
              label: (one) => `Tick ${one.id}`,
              bar: (chosen, clear) => (
                <BulkDecide
                  chosen={chosen}
                  onSent={(ids) => {
                    setSent((before) => new Set([...before, ...ids]));
                    clear();
                  }}
                />
              ),
            }}
          />
        )}
        {sent.size > 0 && <p role="status">{sent.size} sent. The factory picks them up in a few minutes.</p>}
        <KnownMistakes mistakes={known} />
      </Body>
    </>
  );
}
