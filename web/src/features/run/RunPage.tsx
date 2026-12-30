import { useState } from "react";

import { useNow, useRun } from "../../api/queries";
import { replyTo } from "../../api/reply";
import type { RunView } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import { BUTTON, LOOKS } from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import Icon from "../../components/Icon";
import Loading from "../../components/Loading";
import Markdown from "../../components/Markdown";
import Note from "../../components/Note";
import Sheet from "../../components/Sheet";
import Tabs, { type Tab } from "../../components/Tabs";
import { documentsLink, questionsLink, reviewLink, runLink, type RunRoute } from "../../router";
import { useKept } from "../../useKept";
import QuestionsPage from "../questions/QuestionsPage";
import ReviewPage from "../review/ReviewPage";
import Activity from "./Activity";
import Documents from "./Documents";
import MoreActions, { MoreMenu, type More } from "./MoreActions";
import Overview from "./Overview";

function NoRun({ error }: { error: Error }) {
  return (
    <>
      <Band title="This request can't be shown" />
      <Body>
        <ErrorNote error={error} />
        <p><a href="#/" className="link">Go to Today</a></p>
      </Body>
    </>
  );
}

/** A decision that the factory refused, or that isn't enough yet. It is said where a person decides again. */
function Answered({ text }: { text: string }) {
  return (
    <div className="mx-auto max-w-[100rem] px-4 pt-5 max-sm:pb-5 sm:px-5 lg:px-6 print:hidden">
      <Note>
        <p className="font-semibold">This still waits. The factory's answer to the last decision:</p>
        <Markdown text={text} />
      </Note>
    </div>
  );
}

/** What a request consists of. A part that needs a person is there only as long as it does, or while it is open. */
function partsOf({ id, page }: RunRoute, view?: RunView, needsYou = false): Tab[] {
  const waiting = view?.current ? view.detail.summary.waiting : null;
  const asks = waiting === "answer";
  const gate = waiting === "gate";
  const parts: (Tab | false)[] = [
    { key: "run", label: "Overview", icon: "overview", href: runLink(id) },
    (asks || page === "questions") && {
      key: "questions", label: "Questions", icon: "question", href: questionsLink(id), attention: asks && needsYou,
      count: asks && needsYou ? view!.detail.questions.length || 1 : undefined,
    },
    (gate || page === "review") && { key: "review", label: "Review", icon: "decide", href: reviewLink(id), attention: gate && needsYou },
    { key: "documents", label: "Documents", icon: "document", href: documentsLink(id), count: view?.detail.documents.filter((doc) => doc.group !== "Prototype").length },
  ];
  return parts.filter((part) => part !== false);
}

/** One request with all of its parts: they are tabs, so each is one click away from the others. */
export default function RunPage({ route }: { route: RunRoute }) {
  const { id, page } = route;
  const run = useRun(id);
  const [docked, setDocked] = useKept("activity", true);
  const [open, setOpen] = useState(false);
  const [more, setMore] = useState<More | null>(null);
  const now = useNow();
  const name = "Parts of this request";
  if (!run.data) {
    if (run.error) return <NoRun error={run.error} />;
    return (
      <>
        <Tabs label={name} tabs={partsOf(route)} now={page} />
        <Loading error={null} />
      </>
    );
  }
  const { detail, messages, busy, current } = run.data;
  const { summary } = detail;
  const { needs_you } = now.ofDetail(detail).summary;
  const reply = needs_you && current && !busy ? replyTo(messages, summary.since) : null;
  const activity = `${BUTTON} ${LOOKS.quiet} aria-expanded:bg-soft aria-expanded:text-ink`;
  const label = <><Icon name="activity" size={18} /><span className="hidden sm:inline">Activity</span></>;
  const canDock = page === "run";
  return (
    <>
      <Tabs label={name} tabs={partsOf(route, run.data, needs_you)} now={page}>
        <div className="flex shrink-0 items-center gap-1">
          {/* On the overview it stands beside the rest, where there is room. Everywhere else it comes over the page. */}
          {canDock && <button type="button" aria-label="Activity" aria-expanded={docked} onClick={() => setDocked(!docked)} className={`${activity} @max-[72rem]/main:hidden`}>{label}</button>}
          <button type="button" aria-label="Activity" aria-expanded={open} onClick={() => setOpen(true)} className={`${activity} ${canDock ? "@min-[72rem]/main:hidden" : ""}`}>{label}</button>
          {current && <MoreMenu detail={detail} onPick={setMore} />}
        </div>
      </Tabs>
      {reply && page !== "documents" && <Answered text={reply.body} />}
      {page === "run" && <Overview view={run.data} error={run.error} activity={docked} onHideActivity={() => setDocked(false)} onMore={setMore} />}
      {page === "questions" && <QuestionsPage detail={detail} busy={busy} step={route.step} />}
      {page === "review" && <ReviewPage detail={detail} busy={busy} current={current} step={route.step} />}
      {page === "documents" && <Documents detail={detail} file={route.file} />}
      {open && (
        <Sheet side="right" title="Activity" onClose={() => setOpen(false)}>
          <Activity id={id} messages={messages} log={detail.log} documents={detail.documents} needsYou={needs_you} />
        </Sheet>
      )}
      {more && <MoreActions what={more} detail={detail} onClose={() => setMore(null)} />}
    </>
  );
}
