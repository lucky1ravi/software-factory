import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import type { Detail, Review } from "../api/types";
import { asText, changes, message, OWN, record, start, stepsOf, whoCorrects } from "../features/review/picked";
import ReviewPage from "../features/review/ReviewPage";
import { readRoute, reviewLink, useRoute } from "../router";

const REVIEW: Review = {
  decisions: [
    {
      title: "Who can join?", now: "Anyone can join.", why: "You said 100 people.", about: ["Users"], screen: "signup",
      choices: [
        { choice: "Anyone", means: "As it is now", change: "" },
        { choice: "Only people I add", means: "", change: "Only added people can join." },
      ],
    },
    {
      title: "How long may it be down?", now: "One day.", why: "No reminders go out.", about: ["Downtime"],
      choices: [
        { choice: "A day is fine", means: "", change: "" },
        { choice: "4 hours", means: "", change: "At most 4 hours." },
      ],
    },
  ],
  targets: [
    { topic: "Users", target: "100 people", measured: "100 accounts", assumed: false, note: "" },
    { topic: "Speed", target: "2 seconds", measured: "timed", assumed: true, note: "Nobody is in a hurry." },
  ],
  faults: [
    { texts: ["REQ-1; list: It is cut off.\nAsk me@example.org."], title: "It is cut off.", more: "Ask me@example.org.", also: [], open: true, screen: "list", new: true },
    { texts: ["REQ-2: No limit.", "REQ-2: no limits"], title: "No limit.", more: "", also: ["No limits"], open: false, screen: "", new: true },
  ],
  themes: [
    { title: "Signing in", about: "Passwords.", undecided: false, rules: [{ text: "REQ-3, Sign in: 8 characters", title: "Sign in", parts: ["8 characters"] }] },
  ],
};

const DETAIL = {
  summary: { id: "0012-x", issue: 12, title: "To-do list", status: "waiting", waiting: "gate", since: "2026-12-29T10:00:00+00:00" },
  steps: [{ kind: "gate", label: "Scope and prototype", number: 1, state: "waiting" }],
  documents: [{ name: "prototype/index.html", title: "Prototype", group: "Prototype", new: true }],
  actions: {
    approve: "gate-1", send_back: "gate-1",
    send_back_to: [{ agent: "product-analyst", label: "Agent 2" }, { agent: "prototype-builder", label: "Agent 4" }],
  },
  pulls: {}, pull: "", part: "", app_tests: null, seen: "abc", review: REVIEW,
} as unknown as Detail;

/** The same gate, once the agents have worked on it again. */
const AGAIN: Detail = { ...DETAIL, seen: "ghi", summary: { ...DETAIL.summary, since: "2026-12-29T12:00:00+00:00" } };

/** What else there is to do, once this review is over. */
const HOME = {
  runs: [
    { id: "0012-x", title: "To-do list", needs_you: true, waiting: "gate" },
    { id: "0013-y", title: "Loan calculator", needs_you: false, waiting: null },
    { id: "0014-z", title: "Room booking", needs_you: true, waiting: "gate" },
  ],
};

function Here() {
  const route = useRoute();
  return route.page === "review" ? <ReviewPage key={route.id} id={route.id} step={route.step} /> : <p>Another page</p>;
}

function open(detail: Detail = DETAIL) {
  window.location.hash = reviewLink("0012-x");
  let served = detail;
  const fetcher = vi.fn(async (path: string, _init?: RequestInit) =>
    new Response(JSON.stringify(path === "/api/home" ? HOME : { detail: served, messages: [], busy: false, current: true })),
  );
  vi.stubGlobal("fetch", fetcher);
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const shown = render(<QueryClientProvider client={client}><Here /></QueryClientProvider>);
  const sent = () => {
    const call = fetcher.mock.calls.find(([, init]) => init?.method === "POST");
    return call && JSON.parse(String(call[1]?.body));
  };
  /** Something happens to the run, and the open page hears of it. */
  const moveOn = async (next: Detail) => {
    served = next;
    await act(() => client.invalidateQueries());
  };
  return { ...shown, sent, moveOn };
}

const heading = (name: string) => screen.findByRole("heading", { level: 1, name });
const press = async (name: string | RegExp) => userEvent.click(await screen.findByRole("button", { name }));
/** The parts of the review stand at the top. Each can be opened at any time. */
const goTo = async (part: string) => userEvent.click(await screen.findByRole("link", { name: part }));

beforeEach(() => localStorage.clear());
afterEach(() => vi.unstubAllGlobals());

test("every step of a review has an address of its own", () => {
  expect(readRoute(reviewLink("0012-x"))).toEqual({ page: "review", id: "0012-x", step: null });
  expect(readRoute(reviewLink("0012-x", 3))).toEqual({ page: "review", id: "0012-x", step: 3 });
  expect(readRoute("#/run/0012-x/review/nonsense")).toEqual({ page: "review", id: "0012-x", step: null });
});

test("only the parts that a gate has are steps", () => {
  expect(stepsOf(REVIEW).map((step) => step.part)).toEqual(["Look", "Decide", "Decide", "Numbers", "Faults", "Details", "Finish"]);
  expect(stepsOf({ decisions: [], targets: [], faults: [], themes: [] }).map((step) => step.part)).toEqual(["Look", "Finish"]);
});

test("one thing at a time, from the prototype to work that is sent back", async () => {
  const { sent } = open();
  await heading("First, try it");
  expect(screen.queryByText("Who can join?")).toBeNull();
  await press("Start");
  expect(await heading("Who can join?")).toHaveFocus();
  expect(screen.getByRole("link", { name: /Open it large/ })).toHaveAttribute("href", expect.stringMatching(/#signup$/));
  // A number chooses, and Enter goes on.
  await userEvent.keyboard("2");
  expect(screen.getByRole("radio", { name: /Only people I add/ })).toBeChecked();
  await userEvent.keyboard("{Enter}");
  await heading("How long may it be down?");
  await press("Decide later");
  await heading("Are these numbers right?");
  // What a person decided about it stands there, and the number itself can still be wrong.
  expect(screen.getByRole("button", { name: "You decided: Only people I add" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Change: Users, 100 people" })).toBeInTheDocument();
  expect(screen.getByText("Assumed: Nobody is in a hurry.")).toBeInTheDocument();
  await press("Change: Speed, 2 seconds");
  await userEvent.type(screen.getByLabelText(/What it should be instead/), "1 second");
  await press("Next");
  await heading("2 known faults. Which should be put right?");
  expect(screen.getByRole("link", { name: /See the screen : It is cut off/ })).toHaveAttribute("href", expect.stringMatching(/#list$/));
  expect(screen.getByRole("checkbox", { name: "It is cut off." })).toBeChecked();
  expect(screen.getByRole("checkbox", { name: "No limit." })).not.toBeChecked();
  // Another report can be read without opening anything. It may be another fault after all.
  expect(screen.getByText("Also: No limits")).toBeVisible();
  expect(screen.getByText("REQ-2: no limits")).not.toBeVisible();
  await press("Next");
  await heading("1 small rule, already filled in");
  // The only group is open at once.
  expect(screen.getByText("Signing in").closest("details")).toHaveAttribute("open");
  await press("Change: Sign in, 8 characters");
  await userEvent.type(screen.getByLabelText(/What it should be instead/), "12 characters");
  await press("See the result");
  await heading("1 decision is still open");
  // A person reads their own words here, and no codes.
  const rows = screen.getAllByRole("listitem").map((row) => row.textContent);
  expect(rows).toEqual(expect.arrayContaining([
    "Who can join?Only people I addEdit", "How long may it be down?Not decided yetDecide",
    "Speed1 second (now: 2 seconds)Edit", "Fault to put rightIt is cut off.Edit", "Sign in12 charactersEdit",
  ]));
  await press("Send back with 4 changes");
  await heading("Sent back with 4 changes");
  expect(await screen.findByRole("link", { name: "Next for you: Room booking" })).toHaveAttribute("href", "#/run/0014-z/review");
  expect(sent()).toMatchObject({ command: "send-back", gate: "gate-1", agent: "product-analyst", seen: "abc" });
  expect(sent().text.split("\n")).toEqual([
    "Please change these points. Everything else stays as it is.",
    "1. Who can join? Only added people can join.",
    "2. Speed: 1 second (it was: 2 seconds)",
    "3. Put this right. REQ-1; list: It is cut off. Ask me@​example.org.",
    "4. 12 characters (it was: REQ-3, Sign in: 8 characters)",
    "",
    "This is decided, so don't bring it up again:",
    "- Who can join? Only people I add",
  ]);
  expect(localStorage.getItem("review:0012-x")).toBeNull();
});

test("choices stay when the page is closed, and go when there is new work", async () => {
  const first = open();
  await press("Start");
  await userEvent.click(await screen.findByRole("radio", { name: /^Anyone/ }));
  first.unmount();
  const second = open();
  await heading("Who can join?");
  expect(screen.getByRole("radio", { name: /^Anyone/ })).toBeChecked();
  // The app's tests end, for example. The work that the person looks at is the same.
  await second.moveOn({ ...DETAIL, seen: "def" });
  expect(screen.getByRole("radio", { name: /^Anyone/ })).toBeChecked();
  await second.moveOn(AGAIN);
  await heading("First, try it");
  expect(screen.getByText("0 of 2 decisions made")).toBeInTheDocument();
});

test("a page that stays open shows the gate again once the changes are made", async () => {
  const { moveOn } = open();
  await goTo("Finish");
  await press("Send back with 1 change");
  await heading("Sent back with 1 change");
  await moveOn({ ...DETAIL, seen: "def", summary: { ...DETAIL.summary, waiting: null, since: null } });
  await heading("Sent back with 1 change");
  await moveOn(AGAIN);
  await heading("First, try it");
});

test("a gate that is back because its merge failed says why, and can be approved again", async () => {
  const review = { ...REVIEW, decisions: [], faults: [] };
  const { moveOn } = open({ ...DETAIL, review });
  await goTo("Finish");
  await press("Approve gate 1");
  await heading("Your approval is sent");
  const question = "The merge didn't work: GitHub refused it.";
  await moveOn({ ...AGAIN, review, question });
  await heading("First, try it");
  expect(screen.getByText(question)).toBeInTheDocument();
  await goTo("Finish");
  await heading("Nothing to change. Ready to approve");
  expect(screen.getByText(question)).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Approve gate 1" })).toBeEnabled();
});

test("what was known at the last approval is folded away, and is not ticked with the rest", async () => {
  const known = { ...REVIEW.faults[1]!, texts: ["T-001: An old one."], title: "An old one.", new: false };
  const { sent } = open({ ...DETAIL, review: { ...REVIEW, decisions: [], faults: [known, ...REVIEW.faults] } });
  expect(await screen.findByText(/look through 2 numbers, 2 new faults and 1 small rule/)).toBeInTheDocument();
  await goTo("Faults");
  await heading("2 new faults. Which should be put right?");
  expect(screen.getByText("1 fault from before").closest("details")).not.toHaveAttribute("open");
  await press("Tick all");
  await goTo("Finish");
  await press("Send back with 2 changes");
  await heading("Sent back with 2 changes");
  // Both reports go along, because each may say something that the other doesn't.
  expect(sent().text).toContain("2. Put this right. REQ-2: No limit. Also reported as: REQ-2: no limits");
  expect(sent().text).not.toContain("An old one.");
});

test("without anything new, the known faults are one closed line", async () => {
  const faults = REVIEW.faults.map((fault) => ({ ...fault, open: false, new: false }));
  open({ ...DETAIL, review: { ...REVIEW, decisions: [], faults } });
  expect(await screen.findByText(/2 known faults from before/)).toBeInTheDocument();
  await goTo("Faults");
  await heading("No new faults");
  expect(screen.queryByRole("button", { name: "Tick all" })).toBeNull();
});

/** One long theme with two rules for each requirement. */
const LONG: Detail = {
  ...DETAIL,
  review: {
    ...REVIEW,
    themes: [{
      title: "Small rules", about: "", undecided: false,
      rules: Array.from({ length: 14 }, (_, at) => {
        const part = at === 5 ? "The password has 8 characters" : `Point ${at}`;
        return { text: `REQ-${at}, Page ${Math.floor(at / 2)}: ${part}`, title: `Page ${Math.floor(at / 2)}`, parts: [part] };
      }),
    }],
  },
};

test("many small rules are closed by requirement, and can be searched", async () => {
  open(LONG);
  await goTo("Details");
  await heading("14 small rules, already filled in");
  // Two rules of one requirement stand under its name.
  expect(screen.getByText("Page 2").closest("details")).toHaveTextContent("Point 4");
  expect(screen.getByText("Page 2").closest("details")).not.toHaveAttribute("open");
  await userEvent.type(screen.getByRole("searchbox", { name: "Find a rule" }), "PASSWORD");
  expect(screen.getByText('1 rule with "PASSWORD"')).toBeInTheDocument();
  expect(screen.getByText("The password has 8 characters")).toBeInTheDocument();
  expect(screen.getByText("Small rules").closest("details")).toHaveAttribute("open");
  expect(screen.queryByText("Point 4")).toBeNull();
});

test("a search changes nothing that a person opened or wrote", async () => {
  open(LONG);
  await goTo("Details");
  await userEvent.click(await screen.findByText("Page 2"));
  await press("Change: Page 2, Point 4");
  await userEvent.type(screen.getByLabelText("What it should be instead: Page 2, Point 4"), "Another one");
  const search = screen.getByRole("searchbox", { name: "Find a rule" });
  await userEvent.type(search, "point");
  // Every letter goes into the search, although a field for a change is open.
  expect(search).toHaveFocus();
  expect(search).toHaveValue("point");
  expect(screen.getByLabelText("What it should be instead: Page 2, Point 4")).toHaveValue("Another one");
  await userEvent.clear(search);
  expect(screen.getByText("Page 2").closest("details")).toHaveAttribute("open");
  expect(screen.getByText("Page 3").closest("details")).not.toHaveAttribute("open");
});

test("a point that no agent could settle takes a remark", async () => {
  const text = "No program could look at what happens on the servers.";
  const themes = [{ title: "Points to check", about: "", undecided: true, rules: [{ text, title: "", parts: [text] }] }, ...REVIEW.themes];
  const { sent } = open({ ...DETAIL, review: { ...REVIEW, decisions: [], faults: [], themes } });
  await goTo("Details");
  await heading("1 point to check, and 1 small rule");
  expect(screen.getByText(/^Read the points first/)).toBeInTheDocument();
  await press(`Say what should happen: ${text}`);
  await userEvent.type(screen.getByLabelText(`What should happen: ${text}`), "Show me the plan");
  await goTo("Finish");
  await press("Send back with 1 change");
  await heading("Sent back with 1 change");
  expect(sent().text).toContain(`1. Show me the plan (about: ${text})`);
});

test("the agent's own words are there only if they say more", async () => {
  const fault = { also: [], open: false, screen: "", new: true };
  const same = { ...fault, texts: ["T-002: `client()` sends it. Nothing hides it."], title: "client() sends it.", more: "Nothing hides it." };
  open({ ...DETAIL, review: { ...REVIEW, faults: [same, { ...fault, texts: ["REQ-4: It is slow."], title: "It is slow.", more: "" }] } });
  await goTo("Faults");
  await heading("2 known faults. Which should be put right?");
  expect(screen.getAllByText("In the agent's words")).toHaveLength(1);
  expect(screen.getByText("REQ-4: It is slow.")).toBeInTheDocument();
});

test("a gate without a prototype starts with its documents and the change it is about", async () => {
  const plan = { name: "11-release-plan.md", title: "Release plan", group: "Release", new: true, since: "new" as const };
  const text = "GitHub's own tests on this change failed.";
  open({
    ...DETAIL, documents: [plan], app_tests: { result: "failed", text },
    pulls: { "T-001": "https://github.com/x/pull/1", "T-002": "https://github.com/x/pull/2" }, pull: "https://github.com/x/pull/2",
  });
  await heading("First, see what it is about");
  expect(screen.getByRole("link", { name: "Release plan" })).toHaveAttribute("href", "#/run/0012-x/file/11-release-plan.md");
  expect(screen.getAllByRole("link", { name: /on GitHub|Pull request/ }).map((one) => one.getAttribute("href"))).toEqual(["https://github.com/x/pull/2"]);
  // Bad news is there again where a person decides.
  await goTo("Finish");
  expect(screen.getByText(text)).toBeInTheDocument();
});

test("somebody can say it in their own words, and type at once", async () => {
  open();
  await press("Start");
  await userEvent.click(await screen.findByText("Something else"));
  expect(screen.getByRole("radio", { name: /Something else/ })).toBeChecked();
  expect(screen.getByLabelText("What should it be?")).toHaveFocus();
  // A digit in a text is a digit, and not a choice.
  await userEvent.keyboard("Only 2 teams");
  expect(screen.getByLabelText("What should it be?")).toHaveValue("Only 2 teams");
  expect(screen.getByText("1 of 2 decisions made")).toBeInTheDocument();
});

test("what nobody said comes first among the numbers", async () => {
  open();
  await goTo("Numbers");
  await heading("Are these numbers right?");
  const names = screen.getAllByRole("heading").map((one) => one.textContent);
  expect(names).toEqual(["Are these numbers right?", "Nobody said these, so the agents chose", "Speed", "You said these", "Users"]);
});

test("the last page leads back to each choice", async () => {
  open();
  await goTo("Finish");
  await press("Edit: Fault to put right It is cut off.");
  await heading("2 known faults. Which should be put right?");
  await goTo("Finish");
  await press("Decide: How long may it be down? Not decided yet");
  await heading("How long may it be down?");
});

test("a field that opens and closes doesn't lose the keyboard", async () => {
  open();
  await goTo("Numbers");
  await press("Change: Speed, 2 seconds");
  expect(screen.getByLabelText(/What it should be instead/)).toHaveFocus();
  await press("Keep as it was: Speed, 2 seconds");
  expect(screen.getByRole("button", { name: "Change: Speed, 2 seconds" })).toHaveFocus();
});

test("without a change it can be approved, and the choices go into the record", async () => {
  const why = { happened: "", choices: [{ name: "Approve gate 1", does: "You agree on what will be built." }], routine: true };
  const { sent } = open({ ...DETAIL, why, review: { ...REVIEW, faults: [REVIEW.faults[1]!] } });
  await press("Start");
  await heading("Who can join?");
  await userEvent.keyboard("1{Enter}");
  await heading("How long may it be down?");
  await userEvent.keyboard("1");
  await goTo("Finish");
  await heading("Nothing to change. Ready to approve");
  expect(screen.getByText("When you approve, you agree on what will be built. 1 known fault stays in for now.")).toBeInTheDocument();
  await press("Approve gate 1");
  await heading("Your approval is sent");
  expect(sent()).toMatchObject({ command: "approve", gate: "gate-1", text: "decided: Who can join? Anyone; How long may it be down? A day is fine" });
});

test("approving without the changes asks first", async () => {
  const { sent } = open();
  await goTo("Finish");
  await press("Approve without the changes");
  expect(sent()).toBeUndefined();
  const alert = screen.getByRole("alert");
  expect(alert).toHaveTextContent("Then nobody makes the 1 change");
  await userEvent.click(within(alert).getByRole("button", { name: "Yes, approve it as it is" }));
  await waitFor(() => expect(sent()).toMatchObject({ command: "approve", gate: "gate-1", text: "" }));
});

test("a refusal by the server is shown where the button is, and nothing is lost", async () => {
  open();
  await goTo("Finish");
  await screen.findByRole("button", { name: "Send back with 1 change" });
  vi.stubGlobal("fetch", vi.fn(async (_path: string, init?: RequestInit) =>
    init?.method === "POST"
      ? new Response(JSON.stringify({ error: "The run has moved on." }), { status: 409 })
      : new Response(JSON.stringify({ detail: DETAIL, messages: [], busy: false, current: true })),
  ));
  await press("Send back with 1 change");
  expect(within(screen.getByRole("contentinfo")).getByRole("alert")).toHaveTextContent("The run has moved on.");
  expect(localStorage.getItem("review:0012-x")).not.toBeNull();
});

test("someone who can't decide can still copy the review", async () => {
  const user = userEvent.setup();
  open({ ...DETAIL, actions: { ...DETAIL.actions, approve: null } });
  await user.click(await screen.findByRole("link", { name: "Finish" }));
  await heading("Your review");
  expect(screen.getByText(/You can't decide at this gate/)).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Send back|Approve/ })).toBeNull();
  await user.click(screen.getByRole("button", { name: "Copy" }));
  expect(await screen.findByText("Copied.")).toBeInTheDocument();
  expect(await navigator.clipboard.readText()).toContain("# Review: To-do list");
});

test("a run that waits at no gate has nothing to review", async () => {
  open({ ...DETAIL, summary: { ...DETAIL.summary, waiting: "answer" } });
  await heading("Nothing to review now");
});

test("faults of the screens alone go to the prototype's builder", () => {
  const picked = start(REVIEW);
  expect(whoCorrects(DETAIL, picked)).toBe("prototype-builder");
  expect(whoCorrects(DETAIL, { ...picked, more: "And a logo" })).toBe("product-analyst");
  expect(whoCorrects(DETAIL, { ...picked, faults: { 0: true, 1: true } })).toBe("product-analyst");
  expect(whoCorrects(DETAIL, { ...picked, agent: "product-analyst" })).toBe("product-analyst");
});

test("own words count once they are written, and an agent's text notifies nobody", () => {
  const picked = { ...start(REVIEW), decided: { 0: OWN } };
  expect(changes(REVIEW, picked).map((one) => one.order)).toEqual(["Put this right. REQ-1; list: It is cut off. Ask me@​example.org."]);
  expect(record(REVIEW, picked)).toBe("");
  const written = { ...picked, own: { 0: "Only my team" } };
  expect(changes(REVIEW, written)[0]?.order).toBe("Who can join? Only my team");
  expect(message(REVIEW, written)).toContain("- Who can join? Only my team");
});

test("a wish without any choice goes as it was typed", () => {
  const picked = { ...start(REVIEW), faults: {}, more: "Add a logo." };
  expect(message(REVIEW, picked)).toBe("Add a logo.");
});

test("the text to keep has everything, also what was not touched", () => {
  const text = asText(DETAIL, start(REVIEW));
  const all = [
    "Who can join? Not decided. Now: Anyone can join.", "Users: 100 people", "Speed: 2 seconds (nobody said this) Assumed: Nobody is in a hurry.",
    "To put right: It is cut off.", "Stays for now: No limit. Also reported: No limits", "## Signing in", "REQ-3, Sign in: 8 characters",
  ];
  for (const line of all) expect(text).toContain(line);
});
