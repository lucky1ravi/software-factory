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
          <div className="grid items-start gap-5 xl:grid-cols-2">
            {reports.data.map((report) => (
              <Card key={report.id} title={when(report.at)}>
                <Markdown text={report.body} />
              </Card>
            ))}
          </div>
        </Body>
      )}
    </>
  );
}
