import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactNode } from "react";

import type { Detail } from "../api/types";
import { ApiError, tryAgain } from "../api/client";
import Markdown from "../components/Markdown";
import ConnectPage from "../features/connect/ConnectPage";
import { phasesOf, stateOf, together } from "../components/phases";
import Track from "../components/Track";
import Activity from "../features/run/Activity";
import { activity } from "../features/run/history";
import CreateAppForm from "../features/run/CreateAppForm";
import DecisionPanel from "../features/run/DecisionPanel";
import DesignDocumentsCard from "../features/run/DesignDocumentsCard";
import DocumentView from "../features/run/DocumentView";
import Documents from "../features/run/Documents";
import PrototypeCard from "../features/run/PrototypeCard";
import RunHeader from "../features/run/RunHeader";
import ScreensCard, { newestScreens } from "../features/run/ScreensCard";
import KnownMistakes from "../features/lessons/KnownMistakes";
import BulkDecide from "../features/lessons/BulkDecide";
import LessonCard from "../features/lessons/LessonCard";
import { partsOf } from "../features/report/parts";
import Estimate from "../features/request/Estimate";
import NewRequestPage from "../features/request/NewRequestPage";
import Modules, { NextModule, useNextModules } from "../features/today/Modules";
import SettingsPage from "../features/settings/SettingsPage";
import { toCsv } from "../components/csv";
import DataTable, { type TableView } from "../components/DataTable";
import { allProducts } from "../features/today/products";
import Releases from "../features/today/Releases";
import RunRow from "../features/today/RunRow";
import StarterFixes from "../features/today/StarterFixes";
import { inApp } from "../features/run/inApp";
import { startFile } from "../features/run/startFile";
import { documentsLink, readRoute, runLink } from "../router";
import Progress from "../features/run/Progress";

function show(ui: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>);
}

const DETAIL: Detail = {
  summary: {
    id: "0012-x", issue: 12, title: "Move later", app: "smart-queue", type: "change", status: "waiting",
    waiting: "gate", since: null, needs_you: true, working_on: "", headline: "Waits for your approval",
    spent_usd: 2, held_usd: 0, limit_usd: 40, steps_done: 1, steps: 2, started_at: "2026-12-23T10:00:00+00:00",
    started_by: "me", track: [],
  },
  steps: [
    { kind: "gate", label: "Scope and prototype", number: 1, task: null, state: "waiting", tries: 0, usd: 0 },
  ],
  tasks: [],
  documents: [],
  actions: {
    approve: "gate-1", send_back: "gate-1",
    send_back_to: [{ agent: "product-analyst", label: "Agent 2, Product Analyst" }],
    answer: false, again: false, advice_needed: false, resume: false, needs_app_name: false, create_app: false, stop: true, limit: true, change: false, documents: false,
  },
  review: { decisions: [], targets: [], faults: [], themes: [] },
  question: "", questions: [], targets: [], assumptions: [], notes: [], open_points: [], left_over: [], pulls: {}, pull: "", part: "", app_tests: null, minutes_used: 1, minutes_limit: 360, log: [],
  seen: "abc",
  agents: [{ agent: "product-analyst", label: "Agent 2, Product Analyst" }], feedback: true,
};

function answerWith(status: number, body: object) {
  const fetcher = vi.fn(async (_path: string, _init?: RequestInit) => new Response(JSON.stringify(body), { status }));
  vi.stubGlobal("fetch", fetcher);
  return fetcher;
}

/** What a page sent to the server, without what it only read. */
const posted = (fetcher: ReturnType<typeof answerWith>) => fetcher.mock.calls.filter(([, init]) => init?.method === "POST");

afterEach(() => {
  vi.unstubAllGlobals();
  sessionStorage.clear();
});

test("approving sends the gate with what was seen and the guard header", async () => {
  const fetcher = answerWith(200, { sent: "/approve gate-1" });
  show(<DecisionPanel id="0012-x" detail={DETAIL} busy={false} onMore={vi.fn()} />);
  await userEvent.click(screen.getByRole("button", { name: "Approve gate 1" }));
  expect(await screen.findByText(/Sent. The factory picks it up/)).toBeInTheDocument();
  // It can't be sent twice.
  expect(screen.queryByRole("button", { name: "Approve gate 1" })).toBeNull();
  const [path, init] = posted(fetcher)[0]!;
  expect(path).toBe("/api/runs/0012-x/decision");
  expect(JSON.parse(String(init?.body))).toEqual({ command: "approve", gate: "gate-1", seen: "abc" });
  expect(init?.headers).toMatchObject({ "x-factory-app": "1" });
});

test("approving without a look at the review asks once more", async () => {
  const fetcher = answerWith(200, { sent: "/approve gate-1" });
  const targets = [{ topic: "Users", target: "12 people", measured: "12 accounts", assumed: false, note: "" }];
  show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, review: { ...DETAIL.review, targets } }} busy={false} onMore={vi.fn()} />);
  await userEvent.click(screen.getByRole("button", { name: "Approve gate 1" }));
  expect(screen.getByRole("alert")).toHaveTextContent("Then the work goes on as it is now, without your review.");
  expect(posted(fetcher)).toEqual([]);
  await userEvent.click(screen.getByRole("button", { name: "Yes, approve it" }));
  expect(await screen.findByText(/Sent. The factory picks it up/)).toBeInTheDocument();
});

test("the note that a decision was sent goes away when the run moves on", async () => {
  answerWith(200, { sent: "/approve gate-1" });
  const client = new QueryClient();
  const panel = (seen: string) => (
    <QueryClientProvider client={client}>
      <DecisionPanel id="0012-x" detail={{ ...DETAIL, seen }} busy={false} onMore={vi.fn()} />
    </QueryClientProvider>
  );
  const { rerender } = render(panel("abc"));
  await userEvent.click(screen.getByRole("button", { name: "Approve gate 1" }));
  expect(await screen.findByText(/Sent. The factory picks it up/)).toBeInTheDocument();
  rerender(panel("def"));
  expect(screen.queryByText(/Sent. The factory picks it up/)).toBeNull();
});

test("the questions go away once the answer is sent", async () => {
  answerWith(200, { sent: "/answer ok" });
  const asked = {
    ...DETAIL, question: "How long?", summary: { ...DETAIL.summary, waiting: "answer" }, actions: { ...DETAIL.actions, approve: "", answer: true },
  };
  show(<DecisionPanel id="0012-x" detail={asked} busy={false} onMore={vi.fn()} />);
  await userEvent.type(screen.getByLabelText("Your answer"), "One day");
  await userEvent.click(screen.getByRole("button", { name: "Send answer" }));
  expect(await screen.findByText(/Sent. The factory picks it up/)).toBeInTheDocument();
  expect(screen.queryByLabelText("Your answer")).toBeNull();
});

test("sending back needs a reason and names who changes it", async () => {
  const fetcher = answerWith(200, { sent: "x" });
  show(<DecisionPanel id="0012-x" detail={DETAIL} busy={false} onMore={vi.fn()} />);
  await userEvent.click(screen.getByRole("button", { name: "Send back" }));
  expect(screen.getByRole("button", { name: "Send back" })).toBeDisabled();
  await userEvent.type(screen.getByLabelText("What should change?"), "Make it 3 places");
  await userEvent.click(screen.getByRole("button", { name: "Send back" }));
  expect(JSON.parse(String(posted(fetcher)[0]![1]?.body))).toMatchObject({
    command: "send-back", agent: "product-analyst", text: "Make it 3 places",
  });
});

test("trying again needs advice when the work was turned down, not after a crash", async () => {
  const stopped = (advice_needed: boolean): Detail => ({
    ...DETAIL,
    summary: { ...DETAIL.summary, waiting: "decision" },
    actions: { ...DETAIL.actions, approve: null, send_back: null, again: true, advice_needed },
  });
  const { unmount } = show(<DecisionPanel id="0012-x" detail={stopped(true)} busy={false} onMore={vi.fn()} />);
  expect(screen.getByRole("button", { name: "Try again" })).toBeDisabled();
  await userEvent.type(screen.getByLabelText("What should the agent do differently?"), "Use the list");
  expect(screen.getByRole("button", { name: "Try again" })).toBeEnabled();
  unmount();
  show(<DecisionPanel id="0012-x" detail={stopped(false)} busy={false} onMore={vi.fn()} />);
  expect(screen.getByRole("button", { name: "Try again" })).toBeEnabled();
});

test("a refusal by the server is shown", async () => {
  answerWith(409, { error: "The run has moved on. Look again before you decide." });
  show(<DecisionPanel id="0012-x" detail={DETAIL} busy={false} onMore={vi.fn()} />);
  await userEvent.click(screen.getByRole("button", { name: "Approve gate 1" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("The run has moved on");
});

test("what agents write can't run code or fetch pictures", () => {
  const { container } = show(
    <Markdown text={'<script>alert(1)</script>\n\n![x](https://evil.example/p.png)\n\n[go](javascript:alert(1))'} />,
  );
  expect(container.querySelector("script, img, a")).toBeNull();
});

test("a drawing is shown as the picture that the server drew, with its title above", () => {
  const drawn = "data:image/svg+xml;base64,PHN2Zy8+";
  const text = '![Every way leads through the app](drawing-1 "Nothing else reaches the data.")\n\n![](drawing-colours)';
  const { container } = show(<Markdown text={text} pictures={{ "drawing-1": drawn, "drawing-colours": drawn }} />);
  const picture = screen.getByRole("img", { name: "Every way leads through the app" });
  expect(picture).toHaveAttribute("src", drawn);
  expect(screen.getByText("Nothing else reaches the data.")).toBeInTheDocument();
  expect(screen.getByRole("img", { name: "What the colours mean" })).toBeInTheDocument();
  expect(container.querySelectorAll("img")).toHaveLength(2);
});

test("the text can't name a picture that the server did not draw", () => {
  const pictures = { "drawing-1": "https://evil.example/p.png", "drawing-2": "data:text/html;base64,PHN2Zy8+" };
  const text = "![a](drawing-1)\n\n![b](drawing-2)\n\n![c](drawing-3)\n\n![d](constructor)\n\n![e](toString)";
  const { container } = show(<Markdown text={text} pictures={pictures} />);
  expect(container.querySelector("img")).toBeNull();
  expect(screen.getByText("[picture: d]")).toBeInTheDocument();
});

test("links to this run's files open in the app, and no others", () => {
  const link = inApp("0012-x", [{ name: "02-prd.md", title: "Requirements", group: "Scope", new: true }]);
  const base = "https://github.com/o/r/blob/factory-runs/.factory/runs/";
  expect(link(`${base}0012-x/02-prd.md`)).toBe("#/run/0012-x/file/02-prd.md");
  expect(link(`${base}0013-y/02-prd.md`)).toBeNull();
  expect(link(`${base}0012-x/state.json`)).toBeNull();
});

test("addresses in the app", () => {
  expect(readRoute(runLink("0012-x", "prototype/index.html"))).toEqual({
    page: "documents", id: "0012-x", file: "prototype/index.html",
  });
  expect(readRoute(documentsLink("0012-x"))).toEqual({ page: "documents", id: "0012-x", file: null });
  expect(readRoute("#/money")).toEqual({ page: "money" });
  expect(readRoute("#/nonsense")).toEqual({ page: "today" });
});

test("the newest document to check opens first", () => {
  const doc = (name: string, isNew: boolean) => ({ name, title: name, group: "Scope", new: isNew });
  expect(startFile([doc("00-request.md", false), doc("02-prd.md", true), doc("03-x.md", true)])).toBe("03-x.md");
  expect(startFile([doc("00-request.md", false)])).toBe("00-request.md");
});

test("documents are folded by stage and task, and only the shown file's section is open", async () => {
  answerWith(200, { title: "Requirements", text: "x", kind: "text", details: [] });
  const doc = (name: string, title: string, group: string, isNew = false) => ({ name, title, group, new: isNew });
  const documents = [
    doc("tasks/T-001/09-build-log.md", "T-001: Build log", "Build", true),
    doc("02-prd.md", "Requirements", "Scope"),
    doc("05-architecture.md", "Architecture", "Design"),
  ];
  show(<Documents file="02-prd.md" detail={{ ...DETAIL, documents }} />);
  const folds = () => [...screen.getByRole("navigation", { name: "Documents" }).querySelectorAll("summary")];
  // A task's fold stands inside its stage, so it is listed also while the stage is shut.
  expect(folds().map((one) => one.textContent)).toEqual(["Scope1", "Design1", "BuildNew1", "Task T-001New1"]);
  expect(folds().map((one) => one.parentElement!.hasAttribute("open"))).toEqual([true, false, false, false]);
  await userEvent.click(folds()[2]!);
  await userEvent.click(screen.getByText("Task T-001"));
  expect(screen.getByRole("link", { name: /Build log/ })).toBeInTheDocument();
  await userEvent.click(folds()[0]!);
  expect(folds()[0]!.parentElement!.hasAttribute("open")).toBe(false);
});

test("a lesson is approved with the wording on screen", async () => {
  const fetcher = answerWith(200, { sent: true });
  show(
    <LessonCard
      lesson={{
        id: "L1", agent: "builder", agent_title: "Agent 9, Builder", app: "smart-queue", kind: "avoid",
        text: "Old words", said: "Old words", by: "me", at: "2026-12-23T10:00:00+00:00", run_id: "0012-x",
        status: "waiting", where: "runs on smart-queue", everywhere: false, client: false, repeats: 0, never: "", always: "", like: "", like_text: "", doubts: [], examples: 0, test: "" as const, test_note: "",
      }}
    />,
  );
  const box = screen.getByLabelText("What the agent will read");
  await userEvent.clear(box);
  await userEvent.type(box, "New words");
  await userEvent.click(screen.getByRole("button", { name: "Approve" }));
  expect(await screen.findByText(/Sent. The factory picks it up/)).toBeInTheDocument();
  const [path, init] = fetcher.mock.calls[0]!;
  expect(path).toBe("/api/lessons/L1");
  expect(JSON.parse(String(init?.body))).toEqual({ approve: true, text: "New words", everywhere: false, never: "", always: "" });
});

const lesson = {
  id: "L2", agent: "builder", agent_title: "Agent 9, Builder", app: "shop", kind: "avoid" as const,
  text: "Old words", said: "Old words", by: "me", at: "2026-12-23T10:00:00+00:00", run_id: "0012-x",
  status: "waiting" as const, where: "runs on shop", everywhere: false, client: false, repeats: 0, never: "", always: "", like: "", like_text: "", doubts: [], examples: 0, test: "" as const, test_note: "",
};

test("a client's words can't be used in every run as they are", async () => {
  show(<LessonCard lesson={{ ...lesson, client: true }} />);
  await userEvent.click(screen.getByLabelText("Use it in every run"));
  expect(screen.getByRole("button", { name: "Approve" })).toBeDisabled();
  expect(screen.getByRole("note")).toHaveTextContent("write it again in general words");
});

test("an approved lesson that was broken again can be changed", async () => {
  show(<LessonCard lesson={{ ...lesson, status: "approved", repeats: 2 }} />);
  expect(screen.getByText(/It happened again 2 times/)).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "Change" }));
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("a request carries the attached files and links", async () => {
  const fetcher = vi.fn(async (path: string, _init?: RequestInit) =>
    new Response(JSON.stringify(path === "/api/requests" ? { issue: 7 } : []), { status: 200 }));
  vi.stubGlobal("fetch", fetcher);
  show(<NewRequestPage />);
  await userEvent.type(screen.getByLabelText("Short title"), "Tracker");
  await userEvent.type(screen.getByLabelText("What do you want?"), "A list");
  await userEvent.type(screen.getByLabelText(/Links/), "https://example.com/a{enter}https://example.com/b");
  await userEvent.upload(screen.getByLabelText(/Files/), new File(["Rule one"], "prd.txt", { type: "text/plain" }));
  await userEvent.click(screen.getByRole("button", { name: "Send to the factory" }));
  expect(await screen.findByRole("status")).toBeInTheDocument();
  const call = fetcher.mock.calls.find(([path]) => path === "/api/requests")!;
  expect(JSON.parse(String(call[1]?.body))).toMatchObject({
    title: "Tracker",
    links: ["https://example.com/a", "https://example.com/b"],
    files: [{ name: "prd.txt", data: btoa("Rule one") }],
  });
});

const step = (state: string) => ({ kind: "agent", state, label: "An agent", number: 2 });
const gate = (number: number, state: string) => ({ kind: "gate", state, label: `Gate ${number}`, number });

test("the build phases of a big change are numbered", () => {
  const gate = (number: number) => ({ kind: "gate", state: "later", label: `Gate ${number}`, number });
  const step = { kind: "agent", state: "later", label: "Builder" };
  const phases = phasesOf([step, gate(3), step, gate(3), step, gate(4)]);
  expect(phases.map((phase) => phase.name)).toEqual(["Build 1", "Build 2", "Release"]);
});

test("the small track puts the tasks of a big change into one build phase", () => {
  const gate = (number: number, state: string) => ({ kind: "gate", state, label: `Gate ${number}`, number });
  const step = (state: string) => ({ kind: "agent", state, label: "Builder" });
  const phases = together([step("done"), gate(3, "done"), step("waiting"), gate(3, "later"), step("later"), gate(4, "later")]);
  expect(phases.map((phase) => [phase.name, stateOf(phase)])).toEqual([["Build 2/2", "waiting"], ["Release", "later"]]);
  const before = together([step("later"), gate(3, "later"), step("later"), gate(3, "later")]);
  expect(before.map((phase) => phase.name)).toEqual(["Build"]);
});

test("a run is cut into phases at its gates", () => {
  const marks = [step("done"), gate(1, "done"), step("working"), gate(2, "later"), step("later")];
  const phases = phasesOf(marks);
  expect(phases.map((phase) => [phase.name, stateOf(phase)])).toEqual([
    ["Scope", "done"],
    ["Design", "now"],
    ["Docs", "later"],
  ]);
});

test("the track says in words which phase waits for you", () => {
  render(<Track marks={[step("done"), { kind: "gate", state: "waiting", label: "Gate 3" }]} />);
  expect(screen.getByRole("listitem", { name: "Build: waits for you" })).toBeInTheDocument();
});

test("a gate lists what to read before the decision", () => {
  const documents = [
    { name: "02-prd.md", title: "Requirements", group: "Scope", new: true },
    { name: "00-request.md", title: "Your request", group: "Scope", new: false },
  ];
  show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, documents }} busy={false} onMore={vi.fn()} />);
  expect(screen.getByRole("link", { name: "Requirements" })).toHaveAttribute("href", "#/run/0012-x/file/02-prd.md");
  expect(screen.queryByRole("link", { name: "Your request" })).not.toBeInTheDocument();
});

test("a document can be saved as a PDF, with its version and approvals on it", async () => {
  const file = { name: "02-prd.md", kind: "markdown", content: "Words", control: [["Status", "Approved"]] };
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify(file))));
  const print = vi.fn();
  vi.stubGlobal("print", print);
  show(<DocumentView id="0012-x" name="02-prd.md" documents={[]} seen="1" />);
  await userEvent.click(await screen.findByRole("button", { name: "Print or save as PDF" }));
  expect(print).toHaveBeenCalled();
  expect(screen.getByRole("rowheader", { name: "Status", hidden: true })).toBeInTheDocument();
  vi.unstubAllGlobals();
});

test("a request being written is still there after a look elsewhere", async () => {
  answerWith(200, []);
  const first = show(<NewRequestPage />);
  await userEvent.type(screen.getByLabelText("Short title"), "Reminders");
  first.unmount();
  show(<NewRequestPage />);
  expect(screen.getByLabelText("Short title")).toHaveValue("Reminders");
  expect(document.title).toBe("New request - Software factory");
});

test("a refusal isn't asked again, a network fault once", () => {
  expect(tryAgain(0, new ApiError(404, "no"))).toBe(false);
  expect(tryAgain(0, new ApiError(0, "off"))).toBe(true);
  expect(tryAgain(1, new ApiError(502, "off"))).toBe(false);
});

test("a known mistake that is on can be turned off", async () => {
  const fetcher = answerWith(200, { sent: true });
  const one = { id: "K1", rule: "Check it.", source: "testing", url: "", agents: [], every_agent: true, on: true };
  show(<KnownMistakes mistakes={[one, { ...one, id: "K2", on: false }]} />);
  await userEvent.click(screen.getByText("Known from the start (2, 1 off)"));
  expect(screen.getByRole("button", { name: "Turn on K2" })).toBeEnabled();
  await userEvent.click(screen.getByRole("button", { name: "Turn off K1" }));
  expect(await screen.findByText(/Sent. It takes effect/)).toBeInTheDocument();
  const [path, init] = fetcher.mock.calls[0]!;
  expect(path).toBe("/api/known-mistakes/K1");
  expect(JSON.parse(String(init?.body))).toEqual({ on: false });
});

test("the estimate says plainly when there is too little history", async () => {
  answerWith(200, [
    { size: "S", runs: 1, limit_usd: 5, limit_hours: 1, past: null },
    { size: "M", runs: 4, limit_usd: 40, limit_hours: 6,
      past: { usd: 4, usd_low: 2, usd_high: 9, agent_minutes: 10, hours: 72 } },
  ]);
  show(<Estimate />);
  expect(await screen.findByText(/Not enough finished runs to say yet \(1 so far\)/)).toBeInTheDocument();
  expect(screen.getByText(/Usually US\$4.00 \(US\$2.00 to US\$9.00\), 10 minutes of agent work, and 3 days/)).toBeInTheDocument();
});

test("at a gate, the way into the review comes first, and what changed is under it", () => {
  const doc = { title: "Requirements", group: "Scope", new: true };
  const detail: Detail = {
    ...DETAIL,
    question: "The merge didn't work: GitHub refused it.",
    open_points: ["Who may see it?"],
    review: { ...DETAIL.review, faults: [{ texts: ["Who may see it?"], title: "Who may see it?", more: "", also: [], open: true, screen: "", new: true }] },
    documents: [
      { ...doc, name: "02-prd.md", since: "changed" },
      { ...doc, name: "02-brief.md", title: "Brief", since: "same" },
    ],
  };
  const { container } = show(<DecisionPanel id="0012-x" detail={detail} busy={false} onMore={vi.fn()} />);
  expect(screen.getByRole("heading", { name: "Changed since the last decision" })).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "Not changed, and not approved yet" })).toBeInTheDocument();
  const text = container.textContent ?? "";
  const order = ["The merge didn't work", "Start the review", "Approve gate 1", "1 known fault", "Changed since"];
  const places = order.map((words) => text.indexOf(words));
  expect(places).toEqual([...places].sort((a, b) => a - b));
  expect(places[0]).toBeGreaterThanOrEqual(0);
});

test("a gate shows what needs judgement and how much else there is, and no long lists", () => {
  const targets = ["Users: 12 people (measured: 12 accounts)"];
  const assumptions = ["REQ-1, Add a task: the newest task comes first"];
  const choices = [{ choice: "Anyone", means: "", change: "" }, { choice: "My team", means: "", change: "Only my team." }];
  const review = {
    decisions: [{ title: "Who can join?", now: "Anyone.", why: "You said 12.", choices, about: ["Users"] }],
    targets: [{ topic: "Users", target: "12 people", measured: "12 accounts", assumed: false, note: "" }],
    faults: [],
    themes: [{ title: "Tasks", about: "The list.", undecided: false, rules: [{ text: assumptions[0]!, title: "Add a task", parts: ["The newest task comes first"] }] }],
  };
  show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, targets, assumptions, review }} busy={false} onMore={vi.fn()} />);
  expect(screen.getByRole("heading", { name: "1 decision needs your judgement" })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Who can join?" })).toHaveAttribute("href", "#/run/0012-x/review/1");
  expect(screen.getByRole("link", { name: "1 number" })).toHaveAttribute("href", "#/run/0012-x/review/2");
  expect(screen.getByRole("link", { name: "1 small rule" })).toHaveAttribute("href", "#/run/0012-x/review/3");
  expect(screen.getByRole("link", { name: "Start the review" })).toHaveAttribute("href", "#/run/0012-x/review");
  for (const line of [...targets, ...assumptions]) expect(screen.queryByText(line)).toBeNull();
});

test("a long list that the factory folded in its message is folded here too", () => {
  const text = "Before\n\n<details><summary><b>Assumptions.</b> 2 small rules</summary>\n\n- one\n- two\n\n</details>\n\nAfter";
  const { container } = show(<Markdown text={text} />);
  expect(container.querySelector("details:not([open]) > summary")).toHaveTextContent("Assumptions. 2 small rules");
  expect(container.querySelectorAll("details li")).toHaveLength(2);
  expect(container.textContent).not.toMatch(/<|>/);
  expect(screen.getByText("After")).toBeInTheDocument();
});

test("a finished run keeps what was left, and starts a request for it", async () => {
  sessionStorage.clear();
  const detail: Detail = {
    ...DETAIL,
    summary: { ...DETAIL.summary, status: "done", waiting: null, needs_you: false, title: "Amenities", app: "propertyos" },
    actions: { ...DETAIL.actions, approve: null },
    left_over: ["A long name makes the page scroll sideways."],
  };
  show(<DecisionPanel id="0012-x" detail={detail} busy={false} onMore={vi.fn()} />);
  expect(screen.getByText("A long name makes the page scroll sideways.")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("link", { name: "Start a request to fix these" }));
  const draft = JSON.parse(sessionStorage.getItem("new-request")!) as Record<string, string>;
  expect(draft).toMatchObject({ title: "Fix what was left: Amenities", app: "propertyos" });
  expect(draft.want).toContain("- A long name makes the page scroll sideways.");
});

test("connecting an app sends the form and links to the change", async () => {
  const fetcher = vi.fn(async (_path: string, init?: RequestInit) =>
    new Response(JSON.stringify(init?.method === "POST" ? { url: "https://github.com/x" } : { rules: ["python"], private: false, may: true }), { status: 200 }));
  vi.stubGlobal("fetch", fetcher);
  show(<ConnectPage />);
  await userEvent.type(await screen.findByLabelText("Name of the app"), "Clinic Desk");
  await userEvent.type(screen.getByLabelText(/Its repository/), "me/clinic");
  await userEvent.type(screen.getByLabelText(/What is it for/), "Bookings");
  await userEvent.type(screen.getByLabelText(/What does it do today/), "Books times");
  await userEvent.click(screen.getByLabelText("Python"));
  expect(screen.getByText(/repository is public/)).toBeInTheDocument();
  expect(screen.queryByLabelText(/^Client/)).not.toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "Write the change" }));
  expect(await screen.findByRole("link", { name: /merge it on GitHub/ })).toHaveAttribute("href", "https://github.com/x");
  const sent = fetcher.mock.calls.find(([, init]) => init?.method === "POST")!;
  expect(sent[0]).toBe("/api/apps");
  expect(JSON.parse(String(sent[1]?.body))).toMatchObject({ name: "Clinic Desk", rules: ["python"] });
});

const said = (id: number, at: string, by: string, factory: boolean, body: string) => ({ id, at: `2026-12-24T${at}+00:00`, by, factory, body });
const MESSAGES = [
  said(1, "10:20:31", "bot", true, "Agent 2 (Product Analyst) has read the request.\n\n1. Who uses it?"),
  said(2, "10:39:29", "me", false, "/answer /answer ok"),
  said(3, "10:39:51", "bot", true, "Thanks, the answer is saved."),
  said(4, "10:42:13", "bot", true, "Agent 2 (Product Analyst) didn't finish."),
];
const LOG = [
  { at: "2026-12-24T10:20:28+00:00", by: "control program", what: "waits: answer product-analyst" },
  { at: "2026-12-24T12:00:00+00:00", by: "control program", what: "sent a reminder" },
];

test("messages and the run's record make one list, each thing once", () => {
  const [reminder, broke, answered, asked] = activity(MESSAGES, LOG);
  expect(reminder).toMatchObject({ name: "Factory", action: "sent a reminder" });
  expect(broke).toMatchObject({ number: "2", name: "Product Analyst", action: "didn't finish", problem: true });
  expect(answered).toMatchObject({ name: "me", action: "answered", preview: "ok" });
  expect(answered!.body).toContain("**Factory:** Thanks, the answer is saved.");
  expect(asked).toMatchObject({ action: "has read the request", record: ["Factory: waits for an answer"] });
});

test("the headline is the first sentence, and the rest is inside", () => {
  const [entry] = activity([said(9, "12:00:00", "bot", true, "**Agent 3 (Spec Critic) is done.** I read 02-prd.md. All fine.")], []);
  expect(entry).toMatchObject({ action: "is done", preview: "I read 02-prd.md. All fine." });
});

test("a line of the activity has no marks of a list, and calls nobody", () => {
  const [reminder, approved, failed] = activity(
    [
      said(1, "09:00:00", "bot", true, "Agent 12 (Handover & Learning) handed over work that fails a check:\n\n- 12-lessons.md is empty"),
      said(2, "10:00:00", "bot", true, "@me approved Gate 3: Merge."),
      said(3, "16:00:00", "bot", true, "@me This has waited 6 hours.\n\n**Gate 4: Production. Your decision is needed.**"),
    ],
    [],
  );
  expect(reminder).toMatchObject({ name: "Factory:", action: "This has waited 6 hours", preview: "Your decision at Gate 4: Production" });
  expect(approved).toMatchObject({ name: "Factory:", action: "me approved Gate 3" });
  expect(failed).toMatchObject({ problem: true, preview: "12-lessons.md is empty" });
});

test("an entry opens to its whole text, and the list can show one kind", async () => {
  render(<Activity id="0012-x" messages={MESSAGES} log={LOG} documents={[]} needsYou />);
  const entry = screen.getByText("has read the request", { exact: false }).closest("details")!;
  expect(entry).not.toHaveAttribute("open");
  await userEvent.click(entry.querySelector("summary")!);
  expect(entry).toHaveAttribute("open");
  await userEvent.click(screen.getByRole("button", { name: "Open all" }));
  expect(screen.getByRole("button", { name: "Close all" })).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "People" }));
  expect(screen.queryByText("didn't finish", { exact: false })).not.toBeInTheDocument();
  expect(screen.getByText("answered", { exact: false })).toBeInTheDocument();
});

const PROTOTYPE = [
  { name: "prototype/index.html", title: "Prototype you can click", group: "Prototype", new: true },
  { name: "prototype/pictures/phone-1.png", title: "Phone 1", group: "Prototype", new: true },
  { name: "prototype/pictures/laptop-home-wrong.png", title: "Laptop: home wrong", group: "Prototype", new: true },
];

test("a prototype opens in its own tab and can be downloaded", () => {
  show(<PrototypeCard id="0012-x" documents={PROTOTYPE} seen="abc" />);
  const open = screen.getByRole("link", { name: /Open prototype/ });
  expect(open).toHaveAttribute("href", "/preview/0012-x?name=prototype%2Findex.html&v=abc");
  expect(open).toHaveAttribute("target", "_blank");
  expect(screen.getByRole("link", { name: "Download" })).toHaveAttribute(
    "href", "/api/runs/0012-x/prototype?name=prototype%2Findex.html",
  );
  expect(screen.getByText("Screen pictures (2)")).toBeInTheDocument();
});

test("a gate offers the prototype once, not each of its pictures", () => {
  show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, documents: PROTOTYPE }} busy={false} onMore={vi.fn()} />);
  expect(screen.getByRole("link", { name: /Prototype you can click/ })).toHaveAttribute("target", "_blank");
  expect(screen.queryByRole("link", { name: "Phone 1" })).not.toBeInTheDocument();
});

test("a new product's app is made from the run screen", async () => {
  // The list of apps is asked for too, for the choice of one that exists.
  const fetcher = vi.fn(async (path: string, _init?: RequestInit) => new Response(JSON.stringify(path === "/api/apps" ? [] : { sent: "x" }), { status: 200 }));
  vi.stubGlobal("fetch", fetcher);
  const actions = { ...DETAIL.actions, approve: null, send_back: null, resume: true, needs_app_name: true, create_app: true };
  const summary = { ...DETAIL.summary, waiting: "code" };
  show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, summary, actions }} busy={false} onMore={vi.fn()} />);
  const create = screen.getByRole("button", { name: "Create the app" });
  await userEvent.type(screen.getByLabelText("Name of the app"), "Loan Calculator");
  expect(create).toBeDisabled();
  await userEvent.click(screen.getByRole("radio", { name: /One web page/ }));
  await userEvent.click(create);
  const sent = fetcher.mock.calls.find(([path]) => path.endsWith("/decision"))!;
  expect(JSON.parse(String(sent[1]?.body))).toEqual({ command: "new-app", text: "page Loan Calculator", seen: "abc" });
});

test("a request can ask for its new app by name", async () => {
  const fetcher = answerWith(200, []);
  show(<NewRequestPage />);
  await userEvent.type(screen.getByLabelText("Short title"), "Loan calculator");
  await userEvent.type(screen.getByLabelText("What do you want?"), "A home loan calculator");
  await userEvent.selectOptions(screen.getByLabelText("Which app is it about?"), "A new app: create it for me");
  await userEvent.click(screen.getByRole("radio", { name: /One web page/ }));
  await userEvent.type(screen.getByLabelText("Name of the new app"), "Loan Calculator");
  await userEvent.click(screen.getByRole("button", { name: "Send to the factory" }));
  const sent = fetcher.mock.calls.find(([path]) => path === "/api/requests")!;
  expect(JSON.parse(String(sent[1]?.body))).toMatchObject({ app: "", new_app_kind: "page", new_app_name: "Loan Calculator" });
});

const task = (id: string, label: string, state: string, tries = 1, since = "") => ({
  kind: "agent", label, number: 9, task: id, state, tries, usd: 0, since,
});

const merge = (id: string, state: string) => ({
  kind: "gate", label: "Merge", number: 3, task: id, state, tries: 0, usd: 0,
});

test("a building run says what is in hand and shows each task in one line", () => {
  const detail: Detail = {
    ...DETAIL,
    summary: { ...DETAIL.summary, status: "working", needs_you: false },
    tasks: [{ id: "T-001", title: "Set up the page" }, { id: "T-002", title: "Work out the payment" }],
    steps: [
      task("T-001", "Builder", "done"), task("T-001", "Verifier", "done"), task("T-001", "Security Reviewer", "done", 0), merge("T-001", "done"),
      task("T-002", "Builder", "working", 2, "2026-12-23T10:00:00+00:00"), task("T-002", "Verifier", "later", 0), task("T-002", "Security Reviewer", "later", 0), merge("T-002", "later"),
    ],
  };
  show(<Progress detail={detail} />);
  expect(screen.getByText("Builder is working")).toBeInTheDocument();
  expect(screen.getByText(/Task 2 of 2/)).toHaveTextContent("Work out the payment");
  expect(screen.getByText(/Try 2\./)).toHaveTextContent("After this: Verifier, then Security Reviewer, then you decide at Gate 3.");
  expect(screen.getByText("1 of 2 tasks done")).toBeInTheDocument();
  expect(screen.getAllByRole("row")).toHaveLength(3);
  const first = screen.getByRole("row", { name: /Set up the page/ });
  expect(first).toHaveTextContent("not needed");
  expect(screen.getByRole("row", { name: /Work out the payment/ })).toHaveAttribute("aria-current", "step");
});

test("while an agent works there is no second card saying so", () => {
  const working: Detail = {
    ...DETAIL,
    summary: { ...DETAIL.summary, status: "working", waiting: null, needs_you: false, headline: "Agent 9, Builder is working" },
    actions: { ...DETAIL.actions, approve: null, send_back: null },
    steps: [],
  };
  const { container } = show(<DecisionPanel id="0012-x" detail={working} busy onMore={vi.fn()} />);
  expect(container).toBeEmptyDOMElement();
});

test("a new app's size, speed and personal data go along with the request", async () => {
  sessionStorage.clear();
  const fetcher = vi.fn(async (path: string, _init?: RequestInit) =>
    new Response(JSON.stringify(path === "/api/requests" ? { issue: 8 } : []), { status: 200 }));
  vi.stubGlobal("fetch", fetcher);
  show(<NewRequestPage />);
  expect(screen.queryByLabelText("How many people will use it?")).not.toBeInTheDocument();
  await userEvent.type(screen.getByLabelText("Short title"), "To do");
  await userEvent.type(screen.getByLabelText("What do you want?"), "A list");
  await userEvent.selectOptions(screen.getByLabelText("Which app is it about?"), "A new app: create it for me");
  await userEvent.type(screen.getByLabelText("How many people will use it?"), "Only me");
  await userEvent.click(screen.getByRole("button", { name: "Send to the factory" }));
  expect(await screen.findByRole("status")).toBeInTheDocument();
  const call = fetcher.mock.calls.find(([path]) => path === "/api/requests")!;
  const sent = JSON.parse(String(call[1]?.body)) as Record<string, unknown>;
  expect(sent.want).toBe("A list\n\n## Size, speed and personal data\n\n- How many people will use it? Only me");
  expect(sent).not.toHaveProperty("users");
});

test("a public factory warns before anything is sent", async () => {
  sessionStorage.clear();
  vi.stubGlobal("fetch", vi.fn(async (path: string) =>
    new Response(JSON.stringify(path === "/api/home" ? { public: true } : []), { status: 200 })));
  show(<NewRequestPage />);
  expect(await screen.findByRole("note")).toHaveTextContent("Anyone can read what you send.");
});

test("a table is not shown as the short words of a log entry", () => {
  const [entry] = activity([said(9, "10:40:00", "bot", true, "**Agent 1 (Intake & Router) is done.**\n\n| Intake form | |\n| --- | --- |\n| Size | M |\n\nNext: agent 2 (Product Analyst).")], []);
  expect(entry!.preview).toBe("Next: agent 2 (Product Analyst).");
});

test("the new app's name and kind come filled in from the request", async () => {
  const onCreate = vi.fn();
  render(<CreateAppForm disabled={false} asked={{ name: "Todo list", kind: "page" }} onCreate={onCreate} />);
  await userEvent.click(screen.getByRole("button", { name: "Create the app" }));
  expect(onCreate).toHaveBeenCalledWith("page Todo list");
});

test("something that went wrong isn't hidden inside what you did", () => {
  const entries = activity([
    said(1, "10:00:00", "me", false, "/approve gate-2"),
    said(2, "10:00:30", "bot", true, "**I couldn't set up the repository `me/todo`.** The key isn't allowed to."),
  ], []);
  expect(entries.map((entry) => [entry.who, entry.problem])).toEqual([["factory", true], ["person", false]]);
});

test("money held for the step now running is not shown as used", () => {
  show(<RunHeader detail={{ ...DETAIL, summary: { ...DETAIL.summary, spent_usd: 5, held_usd: 3 } }} />);
  expect(screen.getByText("US$2.00")).toBeTruthy();
  expect(screen.getByText(/US\$3\.00 set aside for the step now running/)).toBeTruthy();
});

test("says when the app's own tests on GitHub never started", () => {
  const text = "GitHub's own tests on this change never started, so GitHub has not checked it.";
  show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, app_tests: { result: "not-started", text } }} busy={false} onMore={vi.fn()} />);
  expect(screen.getByText(text)).toBeInTheDocument();
});

test("the pictures show one screen at a time, the first page first", async () => {
  const picture = (name: string) => ({ name, title: name, group: "How it looks", new: true, since: "" as const });
  const all = ["screens/team-phone.png", "screens/phone.png", "screens/team-desktop.png", "screens/desktop.png"].map(picture);
  expect(newestScreens(all)).toHaveLength(4);
  show(<ScreensCard id="0001-x" documents={all} part="" title="Move to another room" seen="1" />);
  expect(screen.getAllByRole("button").map((one) => one.textContent)).toEqual(["First page", "Team"]);
  expect(screen.getAllByRole("region", { name: /^First page, on a/ })).toHaveLength(2);
  await userEvent.click(screen.getByRole("button", { name: "Team" }));
  expect(screen.getAllByRole("region", { name: /^Team, on a/ })).toHaveLength(2);
  expect(screen.queryByRole("region", { name: /^First page/ })).toBeNull();
});

test("the pictures start with the screen that the request names", () => {
  const picture = (name: string) => ({ name, title: name, group: "How it looks", new: true, since: "" as const });
  const all = ["", "add-position-", "today-s-rooms-"].map((name) => picture(`tasks/T-001/screens/${name}desktop.png`));
  show(<ScreensCard id="0001-x" documents={all} part="" title="It shows today's room bookings" seen="1" />);
  expect(screen.getByRole("button", { name: "Today's rooms" })).toHaveAttribute("aria-pressed", "true");
  expect(screen.getByRole("region", { name: "Today's rooms, on a computer" })).toBeInTheDocument();
  expect(screen.queryByRole("region", { name: /^Add position/ })).toBeNull();
});

test("on Today, a button leads straight to what a person has to do", () => {
  const { summary } = DETAIL;
  show(
    <ul>
      <RunRow run={summary} action="Review" />
      <RunRow run={{ ...summary, id: "0014-y", title: "Remind them", waiting: "answer" }} action="Answer" />
      <RunRow run={{ ...summary, id: "0015-z", title: "For somebody else", needs_you: false }} action="Open" />
    </ul>,
  );
  const leads = (name: string) => screen.getByRole("link", { name }).getAttribute("href");
  expect([leads("Review: Move later"), leads("Answer: Remind them"), leads("Open: For somebody else")]).toEqual([
    "#/run/0012-x/review", "#/run/0014-y/questions", "#/run/0015-z",
  ]);
});

test("pictures are looked at together, and not listed among the documents", () => {
  const doc = { group: "", new: true, since: "" as const };
  const documents = [
    { ...doc, name: "tasks/T-001/10-verification.yaml", title: "Independent check" },
    { ...doc, name: "tasks/T-001/screens/phone.png", title: "On a phone" },
  ];
  show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, documents }} busy={false} onMore={vi.fn()} />);
  expect(screen.getByRole("link", { name: "Independent check" })).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: "On a phone" })).toBeNull();
});

test("with two apps, the pictures are those of the app in hand", () => {
  const picture = (name: string) => ({ name, title: name, group: "How it looks", new: true, since: "" as const });
  const all = ["bench-tracker", "room-booking"].map((app) => picture(`apps/${app}/tasks/T-002/screens/desktop.png`));
  expect(newestScreens(all, "apps/bench-tracker")).toEqual([all[0]]);
});

test("a finished run with many known faults folds them away", () => {
  const left = Array.from({ length: 6 }, (_, at) => `Fault ${at}`);
  const { container } = show(<DecisionPanel id="0012-x" detail={{ ...DETAIL, summary: { ...DETAIL.summary, status: "done", waiting: null }, actions: { ...DETAIL.actions, approve: null }, left_over: left }} busy={false} onMore={vi.fn()} />);
  expect(container.querySelector("details:not([open]) > summary")).toHaveTextContent("Known faults and gaps that are still there 6");
});

test("each app says what runs where", () => {
  const release = { version: "1a2b3c4", at: "2026-12-24T10:00:00Z", uat: "passed" as const, newer: "failed" as const };
  const { rerender } = render(<Releases of={{ name: "Shop", readable: true, where: { staging: release } }} />);
  expect(screen.getByRole("listitem")).toHaveTextContent(/Staging: 1a2b3c4, .*, UAT passed\. A newer release failed/);

  rerender(<Releases of={{ name: "Shop", readable: true, where: {} }} />);
  expect(screen.getByText("Not released yet")).toBeInTheDocument();
  rerender(<Releases of={{ name: "Shop", readable: false }} />);
  expect(screen.getByText("Releases can't be read")).toBeInTheDocument();
});

test("an app made from a starter can ask for the starter's later fixes", async () => {
  const fetcher = vi.fn(async (path: string, _init?: RequestInit) => {
    const body = path === "/api/home" ? { me: { login: "me", approver: true } }
      : path === "/api/apps" ? [{ name: "Bench Tracker", about: "", has_code: true, starter: true }]
      : { sent: true };
    return new Response(JSON.stringify(body));
  });
  vi.stubGlobal("fetch", fetcher);
  show(<StarterFixes app="Bench Tracker" />);
  await userEvent.click(await screen.findByRole("button", { name: /Get starter fixes/ }));
  expect(await screen.findByRole("status")).toHaveTextContent("a pull request appears");
  const sent = fetcher.mock.calls.find(([path]) => path === "/api/apps/starter-update")!;
  expect(JSON.parse(String(sent[1]?.body))).toEqual({ app: "Bench Tracker" });
});

test("a planned module can be started once the ones before it are done", async () => {
  const module = (id: string, state: string, waits_for: string[], run_id: string | null = null) => ({
    id, name: `Part ${id}`, release: 1, request: `Add part ${id}.`, state, run_id, waits_for,
    scope_in: [`Thing of ${id}`], scope_out: [], done_when: [], doing: "", spent_usd: 0, open_faults: 0, designed: false, finished_at: null,
  });
  answerWith(200, [{
    app: "Bench Tracker", plan_run: "0001-plan", app_exists: true,
    modules: [module("M1", "done", [], "0002-x"), module("M2", "not_started", []), module("M3", "not_started", ["M2"])],
  }]);
  show(<Modules />);
  expect(await screen.findByText(/1 of 3 done/)).toBeInTheDocument();
  expect(screen.getByText(/Waits for M2/)).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: "Start M3 of Bench Tracker" })).toBeNull();
  await userEvent.click(screen.getByRole("link", { name: "Start M2 of Bench Tracker" }));
  expect(JSON.parse(sessionStorage.getItem("new-request") ?? "{}")).toEqual({
    title: "Bench Tracker M2: Part M2", want: "Add part M2.\n\nIn:\n- Thing of M2", app: "Bench Tracker", new_app_name: "",
  });
});

test("the list of milestones tracks each one", async () => {
  const module = (id: string, state: string, waits_for: string[], more: object = {}) => ({
    id, name: `Part ${id}`, release: null, request: `Add part ${id}.`, state, run_id: null, waits_for,
    scope_in: [], scope_out: [], done_when: [], doing: "", spent_usd: 0, open_faults: 0, designed: false, finished_at: null, ...more,
  });
  const product = (ready: boolean) => [{
    app: "Task Desk", plan_run: "0001-plan", app_exists: true, ready,
    modules: [
      module("M1", "done", [], { wave: 1, requirements: 18, spent_usd: 90, approvals: 4, open_faults: 2, hours: 30 }),
      module("M2", "under_way", [], { wave: 2, requirements: 11, tasks_done: 3, tasks_all: 8, spent_usd: 20, estimate_usd: 55, estimate_hours: 18.3 }),
      module("M3", "not_started", [], { wave: 2, requirements: 16, needs_from_you: ["SMS account"] }),
      module("M4", "not_started", ["M2", "M3"], { wave: 3, requirements: 16 }),
    ],
  }];
  answerWith(200, product(true));
  show(<Modules />);
  expect(await screen.findByText(/18 requirements. You decided 4 times. US\$90.00 in all. 30 hours of work. 2 open points/)).toBeInTheDocument();
  expect(screen.getByText(/11 requirements. 3 of 8 tasks done. US\$20.00 so far. Likely about US\$55.00 and 18.3 hours/)).toBeInTheDocument();
  expect(screen.getByText(/Can be built at the same time as M2. 16 requirements. No estimate yet/)).toBeInTheDocument();
  expect(screen.getByText("You must give this first: SMS account")).toBeInTheDocument();
  expect(screen.getByText(/Waits for M2 and M3/)).toBeInTheDocument();
  // M2 is being built, and M3 doesn't need it: both at the same time.
  expect(screen.getByRole("link", { name: "Start M3 of Task Desk" })).toBeInTheDocument();
});

test("no milestone starts before the design of the whole is approved", async () => {
  const module = (id: string) => ({
    id, name: `Part ${id}`, release: null, request: "x", state: "not_started", run_id: null, waits_for: [],
    scope_in: [], scope_out: [], done_when: [], doing: "", spent_usd: 0, open_faults: 0, designed: false, finished_at: null,
  });
  answerWith(200, [{ app: "Task Desk", plan_run: "0001-plan", app_exists: false, ready: false, modules: [module("M1")] }]);
  show(<Modules />);
  expect(await screen.findByRole("status")).toHaveTextContent("isn't approved yet");
  expect(screen.queryByRole("link", { name: "Start M1 of Task Desk" })).toBeNull();
});

test("a finished module asks to start the next one", async () => {
  const module = (id: string, state: string, waits_for: string[], run_id: string | null = null) => ({
    id, name: `Part ${id}`, release: 1, request: `Add part ${id}.`, state, run_id, waits_for,
    scope_in: [`Thing of ${id}`], scope_out: [], done_when: [], doing: "", spent_usd: 0, open_faults: 0, designed: false, finished_at: state === "done" ? "2026-12-24T10:00:00+00:00" : null,
  });
  answerWith(200, [{
    app: "Bench Tracker", plan_run: "0001-plan", app_exists: true, planned_at: "2026-12-23T10:00:00+00:00",
    modules: [module("M1", "done", [], "0002-x"), module("M2", "not_started", []), module("M3", "not_started", ["M2"])],
  }]);
  function Next() {
    return <>{useNextModules().map((one) => <NextModule key={one.product.app} {...one} />)}</>;
  }
  show(<Next />);
  expect(await screen.findByText("Bench Tracker: M1 is done")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Start next module of Bench Tracker: M2" })).toBeInTheDocument();
  // Nothing of M1 gives a reason, so the next milestone stays the main choice.
  expect(screen.queryByText(/look at the plan before the next one/)).toBeNull();
  await userEvent.click(screen.getByRole("link", { name: "Review the plan of Bench Tracker first" }));
  expect(JSON.parse(sessionStorage.getItem("new-request") ?? "{}")).toMatchObject({
    title: "Review the plan of Bench Tracker after M1", app: "Bench Tracker", plan_first: true,
  });
});

test("a milestone that changed the product offers the look at the plan by itself", async () => {
  const module = (id: string, state: string, more: object = {}) => ({
    id, name: `Part ${id}`, release: null, request: "x", state, run_id: null, waits_for: [],
    scope_in: [], scope_out: [], done_when: [], doing: "", spent_usd: 0, open_faults: 0, designed: false, finished_at: null, ...more,
  });
  answerWith(200, [{
    app: "Task Desk", plan_run: "0001-plan", app_exists: true, planned_at: "2026-12-23T10:00:00+00:00",
    modules: [module("M1", "done", { finished_at: "2026-12-24T10:00:00+00:00", changed_product: true }), module("M2", "not_started")],
  }]);
  function Next() {
    return <>{useNextModules().map((one) => <NextModule key={one.product.app} {...one} />)}</>;
  }
  show(<Next />);
  expect(await screen.findByText(/It changed requirements of the product, so look at the plan before the next one/)).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Review the plan of Task Desk first" })).toBeInTheDocument();
});

test("the next module can be designed early once the current design is approved", async () => {
  const module = (id: string, state: string, waits_for: string[], designed: boolean) => ({
    id, name: `Part ${id}`, release: 1, request: `Add part ${id}.`, state, run_id: null, waits_for,
    scope_in: [], scope_out: [], done_when: [], doing: "", spent_usd: 0, open_faults: 0, designed, finished_at: null,
  });
  answerWith(200, [{
    app: "Bench Tracker", plan_run: "0001-plan", app_exists: true, planned_at: null,
    modules: [module("M1", "under_way", [], true), module("M2", "not_started", ["M1"], false), module("M3", "not_started", ["M2"], false)],
  }]);
  show(<Modules />);
  expect(await screen.findByRole("link", { name: "Design early M2 of Bench Tracker" })).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: /M3 of Bench Tracker/ })).toBeNull();
});

const PROVIDERS = {
  active: "anthropic", may: true, can_save_logins: true, secrets_page: "https://github.com/x/y/settings/secrets/actions",
  providers: [
    {
      id: "anthropic", name: "Anthropic (Claude)", about: "", settings: [],
      logins: [{ name: "ANTHROPIC_API_KEY", label: "API key", help: "", saved: false }],
      models: [{ id: "small", name: "Small" }, { id: "big", name: "Big" }], test: null,
    },
    {
      id: "bedrock", name: "Amazon Bedrock", about: "",
      settings: [{ name: "region", label: "AWS region", help: "", default: "us-east-1", value: "us-east-1", options: [] }],
      logins: [{ name: "AWS_BEARER_TOKEN_BEDROCK", label: "Bedrock API key", help: "", saved: false }],
      models: [{ id: "small", name: "Small" }], test: null,
    },
  ],
  agents: [{ name: "builder", title: "Builder", usual: "small", model: "small" }],
};

test("the models of the agents can be set for the chosen provider", async () => {
  answerWith(200, PROVIDERS);
  show(<SettingsPage section="models" />);
  const list = await screen.findByRole("combobox", { name: "Builder" });
  await userEvent.click(screen.getByRole("button", { name: "All strongest" }));
  expect(list).toHaveValue("big");
  expect(screen.getByRole("radio", { name: /Amazon Bedrock/ })).not.toBeChecked();
});

test("AI providers opens with the models of the agents", async () => {
  answerWith(200, PROVIDERS);
  show(<SettingsPage section={null} />);
  expect(await screen.findByRole("combobox", { name: "Builder" })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Provider and models" })).toHaveAttribute("aria-current", "page");
});

test("each provider has its own page with its settings, test and guide", async () => {
  answerWith(200, PROVIDERS);
  show(<SettingsPage section="bedrock" />);
  expect(await screen.findByRole("textbox", { name: /AWS region/ })).toHaveValue("us-east-1");
  expect(screen.getByRole("link", { name: /Amazon Bedrock/ })).toHaveAttribute("aria-current", "page");
  expect(screen.getByRole("button", { name: "Test connection" })).toBeEnabled();
  expect(screen.getByRole("button", { name: "Refresh" })).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "Setup guide" }));
  expect(screen.getByText("Ask for access to Claude")).toBeInTheDocument();
});

test("a list of a thousand is shown in pages, and can be searched and sorted", async () => {
  const rows = Array.from({ length: 1200 }, (_, index) => ({ name: `Product ${String(index + 1).padStart(4, "0")}`, spent: index }));
  show(
    <DataTable
      name="test"
      rows={rows}
      columns={[
        { key: "name", title: "Product", sort: (row) => row.name, show: (row) => row.name },
        { key: "spent", title: "Used", number: true, sort: (row) => row.spent, show: (row) => row.spent },
      ]}
      id={(row) => row.name}
      words={(row) => row.name}
      start={{ key: "name", down: false }}
      empty="None."
    />,
  );
  expect(screen.getByText("1 to 25 of 1200")).toBeInTheDocument();
  expect(screen.getAllByRole("row")).toHaveLength(26);
  await userEvent.click(screen.getByRole("button", { name: "Next" }));
  expect(screen.getByText("26 to 50 of 1200")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: /^Used/ }));
  expect(screen.getByText("Product 1200")).toBeInTheDocument();
  await userEvent.type(screen.getByRole("searchbox", { name: "Search" }), "0007");
  expect(screen.getByText("1 to 1 of 1")).toBeInTheDocument();
});

test("a product's page has its own address, and a connected app without work is a product", () => {
  expect(readRoute("#/products/Room%20Booking/fixes")).toEqual({ page: "product", name: "Room Booking", tab: "fixes" });
  expect(readRoute("#/products/Shop")).toEqual({ page: "product", name: "Shop", tab: "overview" });
  const fault = { issue: 9, title: "Shop, S2: nobody can pay", body: "", at: "", taken: false };
  expect(allProducts([], [fault], [{ name: "Shop", about: "Sells", has_code: true }])).toMatchObject([{ name: "Shop", about: "Sells", needsYou: 0, faults: 1 }]);
});

test("a table that the server pages asks for what is wanted and shows the total", async () => {
  const asked: TableView[] = [];
  show(
    <DataTable
      name="server"
      source={(view) => {
        asked.push(view);
        return { data: { rows: [{ name: `Run ${view.page}` }], total: 900, page: view.page }, error: null };
      }}
      columns={[{ key: "name", title: "Run", show: (row) => row.name }]}
      id={(row) => row.name}
      words={() => ""}
      start={{ key: "name", down: false }}
      empty="None."
    />,
  );
  expect(screen.getByText("1 to 1 of 900")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "Next" }));
  expect(screen.getByText("Run 1")).toBeInTheDocument();
  expect(asked.at(-1)).toMatchObject({ page: 1, size: 25 });
});

test("a report shows what needs somebody as separate points", () => {
  const parts = partsOf(
    "Agent 14 is done.\n\n### What needs somebody\n\n- **Waiting**, `0012-x`: Gate 1 has waited. Next: approve it.\n- **Cost**: Money runs low. Next: look.\n\nFiles: a.yaml\n\n### Other\n\nText",
  );
  expect(parts.points).toEqual([
    { kind: "Waiting", run: "0012-x", what: "Gate 1 has waited.", next: "approve it." },
    { kind: "Cost", run: "", what: "Money runs low.", next: "look." },
  ]);
  expect(parts.rest).toEqual([{ title: "Other", text: "Text" }]);
  expect(parts.lead).toBe("Agent 14 is done.\n\nFiles: a.yaml");
  expect(partsOf("### What needs somebody\n\nAll is well.").rest).toHaveLength(1);
});

test("several ticked lessons are approved one by one, after a yes", async () => {
  const fetcher = answerWith(200, { sent: true });
  const two = [lesson, { ...lesson, id: "L3" }];
  show(<BulkDecide chosen={two} onSent={() => undefined} />);
  await userEvent.click(screen.getByRole("button", { name: "Approve ticked" }));
  expect(fetcher).not.toHaveBeenCalled();
  await userEvent.click(screen.getByRole("button", { name: "Yes" }));
  await waitFor(() => expect(fetcher).toHaveBeenCalledTimes(2));
  expect(fetcher.mock.calls.map((call) => call[0])).toEqual(["/api/lessons/L2", "/api/lessons/L3"]);
});

test("a file of a list can't run a formula, and keeps commas and quotes", () => {
  expect(toCsv(["Name", "Used"], [['=HYPERLINK("x")', -2], ["a, b", 3]])).toBe(
    'Name,Used\r\n"\'=HYPERLINK(""x"")",-2\r\n"a, b",3\r\n',
  );
});

test("a time in a file of a list is one a spreadsheet reads", () => {
  expect(toCsv(["Sent"], [["2026-05-04T10:30:00+00:00"]])).toMatch(/^Sent\r\n2026-05-0\d \d\d:\d\d\r\n$/);
});

test("the design documents can be downloaded one by one or all together", () => {
  const documents = [
    { name: "02-prd.md", title: "Requirements", group: "Scope", new: false },
    { name: "documents/solution-design.md", title: "Solution design", group: "Design", new: false },
    { name: "documents/architecture.md", title: "Architecture", group: "Design", new: false },
  ];
  show(<DesignDocumentsCard detail={{ ...DETAIL, documents }} busy={false} />);
  expect(screen.getByRole("link", { name: "Download all as Word" })).toHaveAttribute("href", "/api/runs/0012-x/design-documents");
  expect(screen.getAllByRole("link", { name: /^Download .+ as Word$/ })).toHaveLength(3);
  expect(screen.getByRole("link", { name: "Download Solution design as Word" })).toHaveAttribute("href", "/api/runs/0012-x/word?name=documents%2Fsolution-design.md");
  expect(screen.queryByText("Requirements")).toBeNull();
});

test("an older request can still get its design documents", async () => {
  const fetcher = answerWith(200, { sent: "/documents" });
  const { container } = show(<DesignDocumentsCard detail={DETAIL} busy={false} />);
  expect(container).toBeEmptyDOMElement();
  show(<DesignDocumentsCard detail={{ ...DETAIL, actions: { ...DETAIL.actions, documents: true } }} busy={false} />);
  await userEvent.click(screen.getByRole("button", { name: "Write the documents" }));
  expect(await screen.findByText(/^Sent. The factory begins/)).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "Write the documents" })).toBeNull();
  expect(JSON.parse(String(posted(fetcher)[0]![1]?.body))).toEqual({ command: "documents", seen: "abc" });
});
