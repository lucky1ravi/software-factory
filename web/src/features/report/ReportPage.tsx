import { useReports } from "../../api/queries";
import type { Report } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import Markdown from "../../components/Markdown";
import { when } from "../../format";
import { runLink } from "../../router";
import { partsOf } from "./parts";

export function ReportView({ report, newest }: { report: Report; newest: boolean }) {
  const { lead, points, rest } = partsOf(report.body);
  const needs = points.length ? `${points.length} ${points.length === 1 ? "thing needs" : "things need"} somebody` : "";
  return (
    <details open={newest} className="rounded-xl border border-rule bg-sheet shadow-card">
      <summary className="rounded-xl px-4 py-3 font-semibold transition-colors hover:bg-soft/60 sm:px-5">
        {when(report.at)}
        {needs && <span className="ml-3 font-normal text-mute">{needs}</span>}
      </summary>
      <div className="space-y-4 border-t border-rule p-4 sm:p-5">
        {lead && <Markdown text={lead} />}
        {points.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-soft text-mute">
                <tr>
                  {["Problem", "Request", "What happened", "What to do"].map((title) => (
                    <th key={title} scope="col" className="px-3 py-2 font-semibold">{title}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {points.map((point, index) => (
                  <tr key={index} className="border-t border-rule align-top">
                    <td className="px-3 py-2 font-semibold whitespace-nowrap">{point.kind}</td>
                    <td className="px-3 py-2 whitespace-nowrap">
                      {point.run && (
                        <a href={runLink(point.run)} title={point.run} className="link">
                          {point.run.split("-")[0]}
                        </a>
                      )}
                    </td>
                    <td className="px-3 py-2"><Markdown text={point.what} /></td>
                    <td className="px-3 py-2"><Markdown text={point.next} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {rest.map((part) => (
          <details key={part.title}>
            <summary className="py-1 font-semibold">{part.title}</summary>
            <Markdown text={part.text} />
          </details>
        ))}
      </div>
    </details>
  );
}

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
          {reports.data.map((report, index) => (
            <ReportView key={report.id} report={report} newest={index === 0} />
          ))}
        </Body>
      )}
    </>
  );
}
