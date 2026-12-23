import { useLessons } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import LessonCard from "./LessonCard";

export default function LessonsPage() {
  const lessons = useLessons();
  if (!lessons.data) return <Loading error={lessons.error} />;
  const inUse = lessons.data.filter((one) => one.status !== "rejected");
  const waiting = inUse.filter((one) => one.status === "waiting").length;
  return (
    <>
      <Band
        title={waiting ? `${waiting} ${waiting === 1 ? "lesson waits" : "lessons wait"} for you` : "No lesson waits for you"}
        note="Agents read a lesson before their work, but only after you approve it."
      />
      <Body>
        {inUse.length === 0 && (
          <Card>
            <p>Lessons appear here when you send work back, answer a question, or use "Teach the agents" on a run.</p>
          </Card>
        )}
        {inUse.map((lesson) => <LessonCard key={`${lesson.id} ${lesson.status} ${lesson.text}`} lesson={lesson} />)}
      </Body>
    </>
  );
}
