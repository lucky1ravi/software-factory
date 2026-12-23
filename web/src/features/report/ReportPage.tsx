import { useReports } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import Markdown from "../../components/Markdown";
import { when } from "../../format";

export default function ReportPage() {
  const reports = useReports();
  return (
    <>
      <Band title="Daily report" note="What the factory noticed by itself: work that waits too long, and what went wrong." />
      {!reports.data ? (
        <Loading error={reports.error} />
      ) : (
        <Body>
          {reports.data.length === 0 && <Card><p className="text-mute">No report yet. It comes when there is something to say.</p></Card>}
          {reports.data.map((report) => (
            <Card key={report.id}>
              <p className="mb-2 text-sm text-mute">{when(report.at)}</p>
              <Markdown text={report.body} />
            </Card>
          ))}
        </Body>
      )}
    </>
  );
}
