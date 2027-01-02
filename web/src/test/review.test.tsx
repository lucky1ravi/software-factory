import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import type { Basics, Detail, Message, Review } from "../api/types";
import { asText, changes, message, OWN, record, sentenceOf, start, stepsOf, whoCorrects } from "../features/review/picked";
import { readRoute, reviewLink } from "../router";
import { DETAIL as BASE, goTo, heading, homeOf, openApp, press, SUMMARY, talk, viewOf } from "./openApp";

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

const DETAIL: Detail = {
  ...BASE,
  documents: [{ name: "prototype/index.html", title: "Prototype", group: "Prototype", new: true }],
  review: REVIEW,
};

/** The same gate, once the agents have worked on it again. */
const AGAIN: Detail = { ...DETAIL, seen: "ghi", summary: { ...SUMMARY, since: "2026-12-29T12:00:00+00:00" } };

const RUN = `/api/runs/${SUMMARY.id}`;

/** What else there is to do, once this review is over. */
const OTHERS = [
  { ...SUMMARY, id: "0013-y", title: "Loan calculator", status: "working" as const, needs_you: false, waiting: null },
  { ...SUMMARY, id: "0014-z", title: "Room booking", waiting: "answer" },
];

function open(detail: Detail = DETAIL) {
  const answers = (one: Detail, said?: Message[]) => ({ [RUN]: viewOf(one, said), "/api/home": homeOf(one.summary, ...OTHERS) });
  const app = openApp(reviewLink(SUMMARY.id), answers(detail));
  return { ...app, moveOn: (next: Detail, said?: Message[]) => app.moveOn(answers(next, said)) };
}

const texts = (name: string | RegExp) => within(screen.getByRole("region", { name })).getAllByRole("listitem").map((row) => row.textContent);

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

test("the menu and the other parts of the request stay around a review", async () => {
  open();
  await press("Start");
  await heading("Who can join?");
  expect(within(screen.getByRole("navigation", { name: "Main" })).getByRole("link", { name: "Requests" })).toBeInTheDocument();
  const parts = within(screen.getByRole("navigation", { name: "Parts of this request" }));
  expect(parts.getByRole("link", { name: /^Review/ })).toHaveAttribute("aria-current", "page");
  await userEvent.click(parts.getByRole("link", { name: "Overview" }));
  await heading("To-do list");
  // The review goes on where the person stopped.
  expect(screen.getByRole("link", { name: "Go on with the review" })).toHaveAttribute("href", "#/run/0012-x/review");
});

test("one thing at a time, from the prototype to work that is sent back", async () => {
  const { sent } = open();
  await heading("First, try it");
  expect(screen.queryByRole("radio")).toBeNull();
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
  expect(screen.getByRole("link", { name: "You decided: Only people I add" })).toHaveAttribute("href", "#/run/0012-x/review/1");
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
  expect(texts("Your decisions")).toEqual(["Who can join?Only people I addChange", "How long may it be down?Not decided yetDecide"]);
  expect(texts("Also to change")).toEqual([
    "Speed1 second (now: 2 seconds)Change", "Fault to put rightIt is cut off.Change", "Sign in12 charactersChange",
  ]);
  await press("Send back with 4 changes");
  await heading("Sent back with 4 changes");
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
});

test("the end says what happens now, and leads on", async () => {
  open();
  await goTo(/^Your decision/);
  await press("Send back with 1 change");
  await heading("Sent back with 1 change");
  // The fault is on a screen, so the prototype's builder puts it right. Then this gate asks again.
  expect(texts("What happens now")).toEqual(["Prototype Builder", "You decide at Gate 1: Scope and prototype"]);
  expect(screen.getByRole("link", { name: "Next for you: Room booking" })).toHaveAttribute("href", "#/run/0014-z/questions");
  expect(screen.getByRole("link", { name: "Follow this request" })).toHaveAttribute("href", "#/run/0012-x");
  await goTo("Back to Today");
  // The factory hasn't picked it up yet, and still nobody is asked for the same thing again.
  await heading("One thing needs you");
  expect(texts(/^Waiting for you/)).toEqual([expect.stringMatching(/^Room booking/)]);
  expect(texts(/^Under way/)).toContainEqual(expect.stringMatching(/^To-do listSent\. The factory picks it up in about a minute/));
  expect(within(screen.getByRole("navigation", { name: "Main" })).getByRole("link", { name: /^Today/ })).toHaveTextContent("1 waits for you");
  await goTo("Open: To-do list");
  await heading("To-do list");
  const page = within(screen.getByRole("main"));
  expect(page.getByText("Your decision at Gate 1 is sent")).toBeInTheDocument();
  // Here too it is said once, with the way on.
  expect(page.getAllByText(/picks it up/)).toHaveLength(1);
  expect(page.getByRole("link", { name: "Next for you: Room booking" })).toBeVisible();
  expect(page.queryByText(/waits for you|needs you|your turn/i)).toBeNull();
  expect(page.queryByRole("button", { name: /Approve|Send back/ })).toBeNull();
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

test("a review that was begun before the app was updated goes on", async () => {
  // An older app kept fewer things about it.
  localStorage.setItem("review:0012-x", JSON.stringify({ since: SUMMARY.since, picked: { step: 1, decided: { 0: 1 } } }));
  open();
  await heading("Who can join?");
  expect(screen.getByRole("radio", { name: /Only people I add/ })).toBeChecked();
  await goTo(/^Your decision/);
  await heading("1 decision is still open");
  expect(screen.getByRole("button", { name: "Send back with 2 changes" })).toBeEnabled();
});

test("a page that stays open shows the gate again once the changes are made", async () => {
  const { moveOn } = open();
  await goTo(/^Your decision/);
  await press("Send back with 1 change");
  await heading("Sent back with 1 change");
  await moveOn({ ...DETAIL, seen: "def", summary: { ...SUMMARY, waiting: null, since: null, needs_you: false } });
  await heading("Sent back with 1 change");
  await moveOn(AGAIN);
  await heading("First, try it");
});

test("what the factory refused can be decided again, with its answer and with every choice", async () => {
  const { moveOn } = open();
  await goTo(/^Your decision/);
  await userEvent.type(await screen.findByLabelText(/^Anything else/), "Add a logo.");
  await press("Send back with 2 changes");
  await heading("Sent back with 2 changes");
  await moveOn(DETAIL, talk("/send-back gate-1 product-analyst: Please change these points.", "Only **an approver** can do this."));
  await heading("2 decisions are still open");
  expect(screen.getByRole("note")).toHaveTextContent("This still waits. The factory's answer to the last decision:Only an approver can do this.");
  expect(screen.getByLabelText(/^Anything else/)).toHaveValue("Add a logo.");
  expect(screen.getByRole("button", { name: "Send back with 2 changes" })).toBeEnabled();
  // Once the run goes on, nothing of it is left on this device.
  await moveOn({ ...DETAIL, summary: { ...SUMMARY, waiting: null, since: null, needs_you: false } });
  await waitFor(() => expect(localStorage.getItem("review:0012-x")).toBeNull());
});

test("a gate that is back because its merge failed says why, and can be approved again", async () => {
  const review = { ...REVIEW, decisions: [], faults: [] };
  const { moveOn } = open({ ...DETAIL, review });
  await goTo(/^Your decision/);
  await press("Approve gate 1");
  await heading("Your approval is sent");
  const question = "The merge didn't work: GitHub refused it.";
  await moveOn({ ...AGAIN, review, question });
  await heading("First, try it");
  expect(screen.getByText(question)).toBeInTheDocument();
  await goTo(/^Your decision/);
  await heading("Nothing to change. Ready to approve");
  expect(screen.getByText(question)).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Approve gate 1" })).toBeEnabled();
});

test("what was known at the last approval is folded away, and is not ticked with the rest", async () => {
  const known = { ...REVIEW.faults[1]!, texts: ["T-001: An old one."], title: "An old one.", new: false };
  const { sent } = open({ ...DETAIL, review: { ...REVIEW, decisions: [], faults: [known, ...REVIEW.faults] } });
  expect(await screen.findByText(/look through 2 numbers, 2 new faults and 1 small rule/)).toBeInTheDocument();
  await goTo(/^New faults/);
  await heading("2 new faults. Which should be put right?");
  expect(screen.getByText("1 fault from before").closest("details")).not.toHaveAttribute("open");
  await press("Tick all");
  await goTo(/^Your decision/);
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
  await goTo(/^Faults from before/);
  await heading("No new faults");
  expect(screen.queryByRole("button", { name: "Tick all" })).toBeNull();
});

/** One long theme with two rules for each requirement. */
const LONG: Detail = {
  ...DETAIL,
  review: {
    ...REVIEW,
    themes: [{
      title: "Lists", about: "", undecided: false,
      rules: Array.from({ length: 14 }, (_, at) => {
        const part = at === 5 ? "The password has 8 characters" : `Point ${at}`;
        return { text: `REQ-${at}, Page ${Math.floor(at / 2)}: ${part}`, title: `Page ${Math.floor(at / 2)}`, parts: [part] };
      }),
    }],
  },
};

test("many small rules are closed by requirement, and can be searched", async () => {
  open(LONG);
  await goTo(/^Small rules/);
  await heading("14 small rules, already filled in");
  // Two rules of one requirement stand under its name.
  expect(screen.getByText("Page 2").closest("details")).toHaveTextContent("Point 4");
  expect(screen.getByText("Page 2").closest("details")).not.toHaveAttribute("open");
  await userEvent.type(screen.getByRole("searchbox", { name: "Find a rule" }), "PASSWORD");
  expect(screen.getByText('1 rule with "PASSWORD"')).toBeInTheDocument();
  expect(screen.getByText("The password has 8 characters")).toBeInTheDocument();
  expect(screen.getByText("Lists").closest("details")).toHaveAttribute("open");
  expect(screen.queryByText("Point 4")).toBeNull();
});

test("a search changes nothing that a person opened or wrote", async () => {
  open(LONG);
  await goTo(/^Small rules/);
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
  const themes = [{ title: "What nobody could check", about: "", undecided: true, rules: [{ text, title: "", parts: [text] }] }, ...REVIEW.themes];
  const { sent } = open({ ...DETAIL, review: { ...REVIEW, decisions: [], faults: [], themes } });
  await goTo(/^Points to check/);
  await heading("1 point to check, and 1 small rule");
  expect(screen.getByText(/^Read the points first/)).toBeInTheDocument();
  await press(`Say what should happen: ${text}`);
  await userEvent.type(screen.getByLabelText(`What should happen: ${text}`), "Show me the plan");
  await goTo(/^Your decision/);
  await press("Send back with 1 change");
  await heading("Sent back with 1 change");
  expect(sent().text).toContain(`1. Show me the plan (about: ${text})`);
});

test("the agent's own words are there only if they say more", async () => {
  const fault = { also: [], open: false, screen: "", new: true };
  const same = { ...fault, texts: ["T-002: `client()` sends it. Nothing hides it."], title: "client() sends it.", more: "Nothing hides it." };
  open({ ...DETAIL, review: { ...REVIEW, faults: [same, { ...fault, texts: ["REQ-4: It is slow."], title: "It is slow.", more: "" }] } });
  await goTo(/^Known faults/);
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
  expect(screen.getAllByRole("link", { name: /on GitHub|Pull request/ }).map((one) => one.getAttribute("href"))).toEqual(["https://github.com/x/pull/2"]);
  // A document opens beside the review, so nobody loses their place.
  await goTo("Release plan");
  expect(screen.getByRole("dialog", { name: "Release plan" })).toBeInTheDocument();
  await press("Close");
  expect(screen.queryByRole("dialog")).toBeNull();
  await heading("First, see what it is about");
  // Bad news is there again where a person decides.
  await goTo(/^Your decision/);
  expect(screen.getByText(text)).toBeInTheDocument();
});

test("whatever is settled can be looked up from every step", async () => {
  open();
  await goTo(/^Who can join/);
  await press("Look something up");
  const found = within(screen.getByRole("dialog", { name: "What is settled so far" }));
  await userEvent.type(found.getByRole("searchbox", { name: "Find something" }), "2 seconds");
  expect(found.getByText("1 found")).toBeInTheDocument();
  expect(found.getByText("Speed")).toBeVisible();
  await userEvent.click(found.getByRole("button", { name: "Close" }));
  // A digit in the search is a digit, and not a choice.
  for (const choice of screen.getAllByRole("radio")) expect(choice).not.toBeChecked();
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
  await goTo(/^Numbers/);
  await heading("Are these numbers right?");
  const names = within(screen.getByRole("main")).getAllByRole("heading").map((one) => one.textContent);
  expect(names).toEqual(["Are these numbers right?", "Nobody said these, so the agents chose", "Speed", "You said these", "Users"]);
});

test("the last page leads back to each choice", async () => {
  open();
  await goTo(/^Your decision/);
  await goTo("Change: Fault to put right, It is cut off.");
  await heading("2 known faults. Which should be put right?");
  await goTo(/^Your decision/);
  await goTo("Decide: How long may it be down?, Not decided yet");
  await heading("How long may it be down?");
});

test("the list shows where a person was, and what is different because of them", async () => {
  open();
  await press("Start");
  await userEvent.click(await screen.findByRole("radio", { name: /^Anyone/ }));
  await press("Next");
  await userEvent.click(await screen.findByRole("radio", { name: /^4 hours/ }));
  await press("Next");
  await heading("Are these numbers right?");
  const list = within(screen.getByRole("navigation", { name: "Parts of the review" })).getAllByRole("link");
  expect(list.map((one) => one.textContent)).toEqual([
    "Try the prototype, seen", "Who can join?, seen", "How long may it be down?, changed", "Numbers2", "Known faults2", "Small rules1", "Your decision",
  ]);
  expect(list[3]).toHaveAttribute("aria-current", "step");
});

test("a field that opens and closes doesn't lose the keyboard", async () => {
  open();
  await goTo(/^Numbers/);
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
  await goTo(/^Your decision/);
  await heading("Nothing to change. Ready to approve");
  expect(screen.getByText("When you approve, you agree on what will be built. 1 known fault stays in for now.")).toBeInTheDocument();
  await press("Approve gate 1");
  await heading("Your approval is sent");
  expect(sent()).toMatchObject({ command: "approve", gate: "gate-1", text: "decided: Who can join? Anyone; How long may it be down? A day is fine" });
  expect(texts("What happens now")).toEqual(["Architect", "You decide at Gate 2: Design"]);
});

test("approving without the changes asks first", async () => {
  const { sent } = open();
  await goTo(/^Your decision/);
  await press("Approve without the changes");
  expect(sent()).toBeUndefined();
  const alert = screen.getByRole("alert");
  expect(alert).toHaveTextContent("Then nobody makes the 1 change");
  await userEvent.click(within(alert).getByRole("button", { name: "Yes, approve it as it is" }));
  // The record says what the person knew about, and left as it is.
  await waitFor(() => expect(sent()).toMatchObject({ command: "approve", gate: "gate-1", text: "approved without: Fault to put right: It is cut off." }));
});

test("the record of an approval says what was decided, and what nobody changes", () => {
  const picked = { ...start(REVIEW), decided: { 0: 0, 1: 1 }, faults: {}, numbers: { 1: "1 second" }, more: "Add a logo" };
  expect(record(REVIEW, picked, true)).toBe(
    "decided: Who can join? Anyone. approved without: How long may it be down? 4 hours; Speed: 1 second (now: 2 seconds); Also: Add a logo",
  );
});

test("Enter belongs to the field that somebody writes in", async () => {
  open();
  await goTo(/^Numbers/);
  await press("Change: Speed, 2 seconds");
  await userEvent.keyboard("1 second{Enter}");
  await heading("Are these numbers right?");
  expect(screen.getByText("Ctrl")).toBeInTheDocument();
  await userEvent.keyboard("{Control>}{Enter}{/Control}");
  await heading(/^2 known faults/);
  expect(screen.queryByText("Ctrl")).toBeNull();
  // Outside of a field, it goes on.
  await userEvent.keyboard("{Enter}");
  await heading("1 small rule, already filled in");
});

test("a refusal by the server is shown where the button is, and nothing is lost", async () => {
  open();
  await goTo(/^Your decision/);
  const button = await screen.findByRole("button", { name: "Send back with 1 change" });
  const usual = window.fetch;
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) =>
    init?.method === "POST" ? new Response(JSON.stringify({ error: "The run has moved on." }), { status: 409 }) : usual(path, init),
  ));
  await userEvent.click(button);
  const alert = await screen.findByRole("alert");
  expect(alert).toHaveTextContent("The run has moved on.");
  expect(button.closest("footer")).toContainElement(alert);
  expect(localStorage.getItem("review:0012-x")).not.toBeNull();
});

test("someone who can't decide can still copy the review", async () => {
  const user = userEvent.setup();
  open({ ...DETAIL, actions: { ...DETAIL.actions, approve: null } });
  await goTo(/^Your decision/);
  await heading("Your review");
  expect(screen.getByText(/You can't decide at this gate/)).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Send back|Approve/ })).toBeNull();
  await user.click(screen.getByRole("button", { name: "Copy" }));
  expect(await screen.findByText("Copied.")).toBeInTheDocument();
  expect(await navigator.clipboard.readText()).toContain("# Review: To-do list");
});

test("a run that waits at no gate has nothing to review", async () => {
  open({ ...DETAIL, summary: { ...SUMMARY, waiting: "answer" } });
  await heading("Nothing to review now");
  expect(screen.getByRole("link", { name: "Follow this request" })).toBeInTheDocument();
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

test("a wish without any choice goes as it was typed, and among others it says whose words it is", () => {
  const picked = { ...start(REVIEW), faults: {}, more: "Add a logo." };
  expect(message(REVIEW, picked)).toBe("Add a logo.");
  expect(message(REVIEW, { ...picked, decided: { 0: 1 } })).toContain("\n2. In my own words: Add a logo.\n");
});

test("the text to keep has everything, also what was not touched", () => {
  const text = asText(DETAIL, start(REVIEW));
  const all = [
    "Who can join? Not decided. Now: Anyone can join.", "Users: 100 people", "Speed: 2 seconds (nobody said this) Assumed: Nobody is in a hurry.",
    "To put right: It is cut off.", "Stays for now: No limit. Also reported: No limits", "## Signing in", "REQ-3, Sign in: 8 characters",
  ];
  for (const line of all) expect(text).toContain(line);
});

/** What every product like this one has, as the first gate of a new product gets it. */
const BASICS: Basics = {
  example: "a way back for a forgotten password",
  points: [
    { name: "A forgotten password is replaced through a link", expected: "A forgotten password is replaced through a link. It works once.", area: "Accounts", state: "built", words: "A forgotten password", ask: -1 },
    { name: "Who may join?", expected: "Who may join: only by invitation, or everybody by themselves?", area: "Accounts", state: "built", words: "Join by invitation", ask: -1 },
    { name: "When somebody leaves, their open work goes to somebody else", expected: "When somebody leaves, their open work goes to somebody else", area: "Who may do what", state: "out", words: "", ask: -1 },
    { name: "A notice for everybody", expected: 'A notice for everybody, such as "Closed on Monday"', area: "For whoever is in charge", state: "later", words: "", ask: 1 },
    { name: "Which ways besides email?", expected: "Which ways besides email: SMS, or WhatsApp?", area: "Messages", state: "decided", words: "Email only", ask: -1 },
    { name: "Advertising only after a yes", expected: "Advertising only after a yes", area: "Messages", state: "unfit", words: "no advertising is sent", ask: -1 },
    { name: "Bring in what one has from Excel", expected: "Bring in what one has from Excel", area: "Data", state: "later", words: "", ask: -1 },
    { name: "Which other systems must it work with?", expected: "Which other systems must it work with, such as a calendar?", area: "Services of others", state: "decided", words: "No other system", ask: 2 },
  ],
  product: [
    { name: "Do people sign in?", expected: "", area: "", state: "decided", words: "Yes", ask: -1 },
    { name: "Does it take money?", expected: "", area: "", state: "decided", words: "No", ask: 0 },
  ],
  asks: [
    { name: "Does it take money?", expected: "", area: "", state: "decided", words: "No", why: "assumed", title: "", more: "", texts: [], place: "sells" },
    {
      name: "A notice for everybody", expected: 'A notice for everybody, such as "Closed on Monday"', area: "For whoever is in charge", state: "later", words: "", why: "doubted",
      title: "The notice that you asked for is left out.", more: "You asked for it on the first morning.",
      texts: ["S-27, Requirements: The notice that you asked for is left out. You asked for it on the first morning."], place: "S-27",
    },
    { name: "Which other systems must it work with?", expected: "Which other systems must it work with, such as a calendar?", area: "Services of others", state: "decided", words: "No other system", why: "assumed", title: "", more: "", texts: [], place: "S-74" },
  ],
  part: false,
};
const NEW: Review = { ...REVIEW, basics: BASICS };
const PRODUCT: Detail = { ...DETAIL, review: NEW };

test("a new product gets its standard features after the decisions: all at a glance, then one question at a time", () => {
  expect(stepsOf(NEW).map((step) => step.part)).toEqual(["Look", "Decide", "Decide", "Basics", "Basic", "Basic", "Basic", "Numbers", "Faults", "Details", "Finish"]);
  // Without a question there is the one step.
  expect(stepsOf({ ...NEW, basics: { ...BASICS, asks: [] } }).filter((step) => step.part.startsWith("Basic"))).toEqual([{ part: "Basics", at: 0 }]);
});

test("one sentence says how the standard features stand, with only the parts that there are", () => {
  expect(sentenceOf(BASICS)).toBe(
    "Products like this one are expected to have 8 basic things, such as a way back for a forgotten password. 2 are built in, 1 is as you decided, " +
      "2 need a word from you, 1 is left for later, 1 doesn't fit this product and you took 1 out. 1 more question is about the product itself.",
  );
  const built = BASICS.points.filter((one) => one.state === "built");
  expect(sentenceOf({ example: "", points: built, product: [], asks: [], part: false })).toBe("Products like this one are expected to have 2 basic things. 2 are built in.");
});

test("one part of a planned product says that it brings its share, and that the plan gave the rest to other parts", () => {
  const built = BASICS.points.filter((one) => one.state === "built");
  expect(sentenceOf({ example: BASICS.example, points: built, product: [], asks: [], part: true })).toBe(
    "This part of the product brings 2 basic things that products like this one are expected to have, such as a way back for a forgotten password. " +
      "The plan gives the others to other parts. 2 are built in.",
  );
});

test("the standard features are folded by area, and nothing on the page is a code", async () => {
  open(PRODUCT);
  await goTo(/^Standard features/);
  await heading("Standard features: 3 need a word from you");
  expect(screen.getByText(/^Products like this one are expected to have 8 basic things/)).toBeInTheDocument();
  const areas = within(screen.getByRole("main")).getAllByRole("heading", { level: 2 }).map((one) => one.textContent);
  expect(areas).toEqual(["About the product itself", "Accounts", "Who may do what", "For whoever is in charge", "Messages", "Data", "Services of others"]);
  // The same line opens an area and closes it again.
  const accounts = screen.getByText("Accounts").closest("details")!;
  expect(accounts).not.toHaveAttribute("open");
  await userEvent.click(screen.getByText("Accounts"));
  expect(accounts).toHaveAttribute("open");
  expect(within(accounts).getAllByRole("listitem").map((row) => row.textContent)).toEqual(["A forgotten password is replaced through a linkBuilt in", "Who may join?Join by invitationBuilt in"]);
  await userEvent.click(screen.getByText("Accounts"));
  expect(accounts).not.toHaveAttribute("open");
  const rows = (area: string) => within(screen.getByText(area).closest("details")!).getAllByRole("listitem").map((row) => row.textContent);
  expect(rows("About the product itself")).toEqual(["Do people sign in?Yes", "Does it take money?Answer it: Does it take money?Assumed: No"]);
  expect(rows("Who may do what")).toEqual(["When somebody leaves, their open work goes to somebody elseYou took it out"]);
  expect(rows("For whoever is in charge")).toEqual(["A notice for everybodyLeft for laterAnswer it: A notice for everybodyReviewer doubts it"]);
  expect(rows("Messages")).toEqual(["Which ways besides email?Email onlyYou decided", "Advertising only after a yesno advertising is sentDoesn't fit"]);
  expect(rows("Services of others")).toEqual(["Which other systems must it work with?No other systemAnswer it: Which other systems must it work with?Assumed"]);
  expect(screen.getByRole("link", { name: "Answer it: A notice for everybody" })).toHaveAttribute("href", "#/run/0012-x/review/5");
  expect(screen.getByRole("main").textContent).not.toMatch(/S-\d/);
});

test("each standard feature that needs a word is asked by itself, and the answers go to the agents", async () => {
  const { sent } = open(PRODUCT);
  await goTo(/^Standard features/);
  await press("Next");
  // What nobody said: one click says that the guess is right.
  await heading("Does it take money?");
  expect(screen.getAllByText("Standard features: question 1 of 3")[0]).toBeInTheDocument();
  expect(screen.getByText("The guess").nextElementSibling).toHaveTextContent("No");
  expect(screen.getAllByRole("radio").map((one) => one.closest("label")?.textContent)).toEqual(["That's rightKeep it as it is1", "Change itSay what it should be2"]);
  expect(screen.getByText("0 of 5 decisions made")).toBeInTheDocument();
  await userEvent.keyboard("1");
  expect(screen.getByRole("radio", { name: /That's right/ })).toBeChecked();
  expect(screen.getByText("1 of 5 decisions made")).toBeInTheDocument();
  await press("Next");
  // What the reviewer doubts is put right unless a person says otherwise, as a fault is.
  await heading("The notice that you asked for is left out.");
  expect(screen.getByText("Standard feature").nextElementSibling).toHaveTextContent('A notice for everybody, such as "Closed on Monday"');
  expect(screen.getByText("What the reviewer says").nextElementSibling).toHaveTextContent("You asked for it on the first morning.");
  expect(screen.getByText("How it is now").nextElementSibling).toHaveTextContent("Left for later");
  expect(screen.getByRole("radio", { name: /Put it right/ })).toBeChecked();
  await userEvent.click(screen.getByRole("radio", { name: /Leave it as it is/ }));
  await press("Next");
  await heading("Which other systems must it work with?");
  expect(screen.getByText("The question in full").nextElementSibling).toHaveTextContent("Which other systems must it work with, such as a calendar?");
  await userEvent.click(screen.getByText("Change it"));
  await userEvent.keyboard("Our calendar too");
  expect(screen.getByRole("main").textContent).not.toMatch(/S-\d/);
  await goTo(/^Your decision/);
  await heading("2 decisions are still open");
  expect(texts("Your decisions").slice(2)).toEqual([
    "Does it take money?That's rightChange", "The notice that you asked for is left out.Leave it as it isChange", "Which other systems must it work with?Our calendar tooChange",
  ]);
  expect(texts("Also to change")).toEqual(["Fault to put rightIt is cut off.Change"]);
  await press("Send back with 2 changes");
  await heading("Sent back with 2 changes");
  // Only here a standard feature has its number: the agents know it by that.
  expect(sent().text.split("\n")).toEqual([
    "Please change these points. Everything else stays as it is.",
    "1. S-74: Which other systems must it work with? Our calendar too (it was: No other system)",
    "2. Put this right. REQ-1; list: It is cut off. Ask me@​example.org.",
    "",
    "This is decided, so don't bring it up again:",
    "- Does it take money? No",
    "- A notice for everybody: stays as it is (Left for later)",
  ]);
});

test("what the reviewer doubts goes back with its report, once, and an approval records what stays", () => {
  const picked = { ...start(NEW), faults: {} };
  expect(changes(NEW, picked).map((one) => one.order)).toEqual([
    "Put this right. S-27, Requirements: The notice that you asked for is left out. You asked for it on the first morning.",
  ]);
  // One report about two features is one order.
  const twice = { ...BASICS, asks: [...BASICS.asks, { ...BASICS.asks[1]!, name: "People switch off what they don't need", place: "S-32" }] };
  expect(changes({ ...NEW, basics: twice }, { ...start({ ...NEW, basics: twice }), faults: {} })).toHaveLength(1);
  const kept = { ...picked, basics: { 0: 0, 1: 1, 2: OWN }, basicsOwn: { 2: "Our calendar too" } };
  expect(record(NEW, kept)).toBe("decided: Does it take money? No; A notice for everybody: stays as it is (Left for later)");
  expect(record(NEW, kept, true)).toBe(
    "decided: Does it take money? No; A notice for everybody: stays as it is (Left for later). approved without: Which other systems must it work with? Our calendar too",
  );
  expect(message(NEW, { ...picked, basics: { 0: OWN }, basicsOwn: { 0: "Yes, 5 euros a month" } })).toContain("1. sells: Does it take money? Yes, 5 euros a month (it was: No)");
});

test("the first step says how many standard features there are, and how many need a word", async () => {
  open(PRODUCT);
  await heading("First, try it");
  expect(screen.getByText(/look through 8 standard features \(3 need a word from you\), 2 numbers, 2 known faults and 1 small rule, and change only what is wrong\.$/)).toBeInTheDocument();
});

test("the text to keep has the standard features and what was said about them", () => {
  const text = asText(PRODUCT, { ...start(NEW), basics: { 0: 0, 1: 0 } });
  expect(text).toContain("## Standard features\n\nProducts like this one are expected to have 8 basic things");
  expect(text).toContain("- Does it take money? That's right");
  expect(text).toContain("- The notice that you asked for is left out. Put it right");
  expect(text).toContain("- Which other systems must it work with? Not decided. Now: No other system");
});

test("a person reads a fault and a rule in words, and the agents get what they wrote", async () => {
  const fault = { ...REVIEW.faults[0]!, texts: ["REQ-9: S-13 has no test. S-14 has none either."], plain: ["REQ-9: “A forgotten password” has no test. “A second step” has none either."], title: "“A forgotten password” has no test.", more: "“A second step” has none either.", screen: "" };
  const rule = { text: "S-35: email only", plain: "Email only", title: "", parts: ["Email only"] };
  const review = { ...REVIEW, decisions: [], faults: [fault, { ...REVIEW.faults[1]!, plain: ["REQ-2: No limit for “A second step”.", "REQ-2: no limits"] }], themes: [{ ...REVIEW.themes[0]!, rules: [rule] }] };
  open({ ...DETAIL, review });
  await goTo(/^Known faults/);
  await heading("2 known faults. Which should be put right?");
  // The first says nothing more than its title, so it has nothing to open. The second does.
  expect(screen.getByText("REQ-2: No limit for “A second step”.")).toBeInTheDocument();
  expect(screen.getByRole("main").textContent).not.toMatch(/S-\d/);
  expect(changes(review, start(review)).map((one) => one.order)).toEqual(["Put this right. REQ-9: S-13 has no test. S-14 has none either."]);
  expect(asText({ ...DETAIL, review }, start(review))).toContain("- Email only\n");
});

const CUT: Review = {
  ...REVIEW,
  milestones: [
    { id: "M1", name: "My own tasks", done_when: ["A person signs in and adds a task."], has: ["Accounts", "Tasks"], not_yet: ["Sharing"], needs: [], requirements: 9 },
    { id: "M2", name: "Sharing", done_when: ["A person shares a task with somebody."], has: ["Sharing a task"], not_yet: ["Paid plans"], needs: ["M1"], requirements: 6, wave: 2 },
    { id: "M3", name: "Money", done_when: ["A person buys a paid plan."], has: ["Paid plans"], not_yet: [], needs: ["M1"], requirements: 7, wave: 2, needs_from_you: ["An account with a payment service"] },
  ],
};
const LARGE: Detail = {
  ...DETAIL,
  review: CUT,
  actions: { ...DETAIL.actions, send_back_to: [...DETAIL.actions.send_back_to, { agent: "product-planner", label: "Agent 15 (Product Planner)" }] },
};

test("a large product shows its milestones right after the prototype, one at a time", async () => {
  expect(stepsOf(CUT).map((step) => step.part).slice(0, 2)).toEqual(["Look", "Milestones"]);
  open(LARGE);
  await goTo(/^Milestones/);
  await heading("Is this the right order to build it in?");
  expect(screen.getByText(/it is built in 3 milestones\. Each one is a part/)).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "My own tasks" })).toBeInTheDocument();
  expect(screen.getByText("Milestone 1 of 3")).toBeInTheDocument();
  expect(screen.getByText("It builds on nothing before it. It covers 9 requirements.")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Previous milestone" })).toBeDisabled();
  await press("Next milestone");
  expect(screen.getByRole("heading", { name: "Sharing" })).toBeInTheDocument();
  expect(screen.getByText("It builds on M1. It covers 6 requirements. It can be built at the same time as M3.")).toBeInTheDocument();
  await press("Next milestone");
  expect(screen.getByText("An account with a payment service")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Next milestone" })).toBeDisabled();
});

test("a change to the cut alone goes to the planner, and the requirements stay", () => {
  const picked = { ...start(CUT), faults: {}, cut: "Sharing before reminders" };
  expect(changes(CUT, picked).map((one) => one.order)).toEqual(["The cut into milestones: Sharing before reminders"]);
  expect(whoCorrects(LARGE, picked)).toBe("product-planner");
  expect(whoCorrects(LARGE, { ...picked, more: "And a logo" })).toBe("product-analyst");
  expect(whoCorrects(LARGE, { ...picked, cut: undefined })).toBe("product-analyst");
  expect(asText(LARGE, picked)).toContain("- M2, Sharing: A person shares a task with somebody.");
});
