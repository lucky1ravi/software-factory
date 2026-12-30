import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import type { Detail, Question, Step } from "../api/types";
import { compose, OWN, parts, start } from "../features/questions/answers";
import { questionsLink, readRoute, runLink } from "../router";
import { DETAIL as BASE, goTo, heading, homeOf, openApp, press, SUMMARY, viewOf } from "./openApp";

const QUESTIONS: Question[] = [
  { number: 1, question: "Who sees it?", suggested: "Staff", choices: ["Staff", "Everyone"], many: false },
  { number: 2, question: "How are they told?", suggested: "Email", choices: ["Email", "SMS"], many: true },
  { number: 3, question: "How long?", suggested: "2 hours", choices: ["1 hour", "2 hours", "3 hours", "4 hours", "1 day", "2 days"], many: false },
  { number: 4, question: "What if it fails?", suggested: "Try once more", choices: [], many: false },
];

const agent = (number: number, label: string, state: string): Step => ({ kind: "agent", label, number, task: null, state, tries: 1, usd: 1 });

const DETAIL: Detail = {
  ...BASE,
  summary: { ...SUMMARY, waiting: "answer", headline: "Has 4 questions for you" },
  steps: [agent(1, "Intake Router", "done"), agent(2, "Product Analyst", "waiting"), agent(3, "Spec Critic", "later"), { ...BASE.steps[3]!, state: "later" }],
  actions: { ...BASE.actions, approve: null, send_back: null, send_back_to: [], answer: true },
  question: "1. Who sees it?",
  questions: QUESTIONS,
};

const asking = (...questions: Question[]): Detail => ({ ...DETAIL, questions });

const open = (detail: Detail = DETAIL, hash = questionsLink(SUMMARY.id)) =>
  openApp(hash, { [`/api/runs/${SUMMARY.id}`]: viewOf(detail), "/api/home": homeOf(detail.summary) });

const texts = (name: string) => within(screen.getByRole("region", { name })).getAllByRole("listitem").map((row) => row.textContent);
const choices = () => screen.getAllByRole("radio").map((one) => one.closest("label")!.textContent);

beforeEach(() => localStorage.clear());
afterEach(() => vi.unstubAllGlobals());

test("every question has an address of its own", () => {
  expect(readRoute(questionsLink("0012-x"))).toEqual({ page: "questions", id: "0012-x", step: null });
  expect(readRoute(questionsLink("0012-x", 3))).toEqual({ page: "questions", id: "0012-x", step: 3 });
});

test("the overview leads to the questions, without any long list above them", async () => {
  const target = "Users: 100 people (measured: 100 accounts)";
  const review = { ...BASE.review, targets: [{ topic: "Users", target: "100 people", measured: "100 accounts", assumed: false, note: "" }] };
  open({ ...DETAIL, targets: [target], assumptions: ["REQ-1: the newest first"], review }, runLink(SUMMARY.id));
  await screen.findByRole("heading", { name: "The Product Analyst has 4 questions for you" });
  expect(screen.getByRole("link", { name: "Answer the questions" })).toHaveAttribute("href", "#/run/0012-x/questions");
  expect(screen.queryByText(/100 people/)).toBeNull();
  expect(screen.queryByText(/the newest first/)).toBeNull();
  // They are one press away, beside the page.
  await press("Look something up");
  expect(within(screen.getByRole("dialog")).getByText("100 people")).toBeVisible();
});

test("one question at a time, and only the changed answers are sent, each by its number", async () => {
  const { sent, moveOn } = open();
  await heading("Who sees it?");
  // The suggestion is chosen already, and only this question is there.
  expect(choices()).toEqual(["StaffSuggested1", "Everyone2", "Something elseSay it in your own words3"]);
  expect(screen.getByRole("radio", { name: /^Staff/ })).toBeChecked();
  await userEvent.keyboard("2{Enter}");
  expect(await heading("How are they told?")).toHaveFocus();
  expect(screen.getByRole("checkbox", { name: /^Email/ })).toBeChecked();
  await userEvent.click(screen.getByRole("checkbox", { name: /^SMS/ }));
  await press("Next question");
  await heading("How long?");
  await userEvent.click(screen.getByRole("radio", { name: /^1 day/ }));
  await press("Next question");
  await heading("What if it fails?");
  // The last number is always for their own words, and they can type at once.
  await userEvent.keyboard("2Tell the 2 people at the desk.");
  await press("Check your answers");
  await heading("Check your answers");
  expect(texts("Your own answers")).toEqual([
    "Who sees it?EveryoneChange", "How are they told?Email; SMSChange", "How long?1 dayChange", "What if it fails?Tell the 2 people at the deskChange",
  ]);
  await press("Send 4 answers");
  await heading("Your answers are sent");
  expect(sent()).toEqual({
    command: "answer", seen: "abc",
    text: "1: My choice: Everyone\n2: My choice: Email; SMS\n3: My choice: 1 day\n4: Tell the 2 people at the desk",
  });
  expect(texts("What happens now")).toEqual(["Product Analyst", "Spec Critic", "You decide at Gate 1: Scope and prototype"]);
  expect(screen.getByRole("link", { name: "Back to Today" })).toHaveAttribute("href", "#/");
  // The factory may still refuse them. Once the agent goes on, nothing is left on this device.
  expect(localStorage.getItem("answers:0012-x")).not.toBeNull();
  await moveOn({ [`/api/runs/${SUMMARY.id}`]: viewOf({ ...DETAIL, summary: { ...DETAIL.summary, waiting: null, since: null, needs_you: false } }) });
  await waitFor(() => expect(localStorage.getItem("answers:0012-x")).toBeNull());
  await heading("Your answers are sent");
});

test("the last page says which suggestions nobody looked at", async () => {
  const { sent } = open();
  await heading("Who sees it?");
  await press("Next question");
  await heading("How are they told?");
  await goTo("Skip to the end");
  await heading("Check your answers");
  expect(texts("Suggestions that you kept")).toEqual(["Who sees it?StaffChange", "How are they told?EmailChange"]);
  expect(texts("Not looked at yet")).toEqual(["How long?2 hoursChange", "What if it fails?Try once moreChange"]);
  await goTo("Change: How long?, 2 hours");
  await heading("How long?");
  await press("Back");
  await heading("How are they told?");
  await goTo("Skip to the end");
  await press("Accept all suggestions");
  await heading("Your answers are sent");
  expect(sent()).toMatchObject({ command: "answer", text: "ok" });
});

test("accepting every suggestion from the overview asks first", async () => {
  const { sent } = open(DETAIL, runLink(SUMMARY.id));
  await press("Accept all 4 suggestions");
  expect(sent()).toBeUndefined();
  await press("Yes, accept them all");
  expect(await screen.findByText("Sent. The factory picks it up in about a minute.")).toBeInTheDocument();
  expect(sent()).toMatchObject({ command: "answer", text: "ok" });
  // It can't be sent twice.
  expect(screen.queryByRole("link", { name: "Answer the questions" })).toBeNull();
});

test("answers stay when the page is closed, and nobody can then lose them with one press", async () => {
  const first = open();
  await userEvent.click(await screen.findByRole("radio", { name: /^Everyone/ }));
  await press("Next question");
  await heading("How are they told?");
  first.unmount();
  const second = open(DETAIL, runLink(SUMMARY.id));
  expect(await screen.findByRole("link", { name: "Go on with the questions" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Accept all/ })).toBeNull();
  await goTo("Go on with the questions");
  await heading("How are they told?");
  await press("Back");
  await heading("Who sees it?");
  expect(screen.getByRole("radio", { name: /^Everyone/ })).toBeChecked();
  // The next time that the agent asks, it asks something else.
  await second.moveOn({ [`/api/runs/${SUMMARY.id}`]: viewOf({ ...asking(QUESTIONS[2]!), seen: "def", summary: { ...DETAIL.summary, since: "2026-12-30T10:00:00+00:00" } }) });
  await heading("How long?");
  expect(screen.getByRole("radio", { name: /^2 hours/ })).toBeChecked();
});

test("a look at the first question begins nothing", async () => {
  const first = open();
  await heading("Who sees it?");
  first.unmount();
  open(DETAIL, runLink(SUMMARY.id));
  expect(await screen.findByRole("link", { name: "Answer the questions" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Accept all 4 suggestions" })).toBeEnabled();
});

test("without a suggestion nothing is chosen for the person", async () => {
  const { sent } = open(asking({ number: 1, question: "Add the key, then say so.", suggested: "", choices: ["It is done", "Not done yet"], many: false }));
  await heading("Add the key, then say so.");
  for (const choice of screen.getAllByRole("radio")) expect(choice).not.toBeChecked();
  await press("Answer later");
  await heading("Check your answers");
  expect(texts("Still to answer")).toEqual(["Add the key, then say so.No answer yetAnswer"]);
  expect(screen.getByRole("button", { name: "Send 1 answer" })).toBeDisabled();
  await goTo("Answer: Add the key, then say so., No answer yet");
  await userEvent.click(await screen.findByRole("radio", { name: /^Not done yet/ }));
  await press("Check your answers");
  await press("Send 1 answer");
  await heading("Your answers are sent");
  expect(sent()).toMatchObject({ text: "1: My choice: Not done yet" });
});

test("nothing ticked is an answer too, and says so", async () => {
  const { sent } = open(asking(QUESTIONS[1]!));
  await userEvent.click(await screen.findByRole("checkbox", { name: /^Email/ }));
  expect(screen.getByText(/your answer is "none of these"/)).toBeInTheDocument();
  await press("Check your answers");
  await press("Send 1 answer");
  await heading("Your answers are sent");
  expect(sent()).toMatchObject({ text: "2: My choice: none of these" });
});

test("something else without a word is no answer yet, also beside other ticks", async () => {
  const { sent } = open(asking(QUESTIONS[1]!));
  await userEvent.click(await screen.findByRole("checkbox", { name: /^SMS/ }));
  await userEvent.click(screen.getByRole("checkbox", { name: /^Something else/ }));
  await press("Answer later");
  await heading("Check your answers");
  expect(texts("Still to answer")).toEqual(['How are they told?You chose "Something else", but wrote nothing yetAnswer']);
  expect(screen.getByRole("button", { name: "Send 1 answer" })).toBeDisabled();
  await press("Back");
  await userEvent.type(await screen.findByLabelText("Your own answer"), "A call.");
  await press("Check your answers");
  await press("Send 1 answer");
  await heading("Your answers are sent");
  expect(sent()).toMatchObject({ text: "2: My choice: Email; SMS; A call" });
});

test("text that isn't a list of questions gets one box", async () => {
  const { sent } = open({ ...DETAIL, question: "Which team is it for?", questions: [] });
  await heading("The Product Analyst asks");
  expect(screen.getByText("Which team is it for?")).toBeInTheDocument();
  await userEvent.type(screen.getByLabelText("Your answer"), "For the shop.");
  await press("Send answer");
  await heading("Your answers are sent");
  expect(sent()).toMatchObject({ command: "answer", text: "For the shop." });
});

test("somebody who may not answer can still look", async () => {
  open({ ...DETAIL, actions: { ...DETAIL.actions, answer: false } });
  await heading("Who sees it?");
  await goTo("Skip to the end");
  await heading("Check your answers");
  expect(screen.getByText(/only an approver or the person who sent this request can answer/)).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Send|Accept/ })).toBeNull();
});

test("a long question shows only the question itself in large letters", async () => {
  const before = "The request asks for a list of amenities, and the app already has a list of facilities that staff keep, e.g. pools and gyms.";
  const asked = "Are these the same thing?";
  const after = "If they are, nothing new is needed and only the name on the screen changes.";
  expect(parts(`${before} ${asked} ${after}`)).toEqual([before, asked, after]);
  expect(parts("Who sees it?")).toEqual(["", "Who sees it?", ""]);
  open(asking({ number: 2, question: `${before} ${asked} ${after}`, suggested: "Yes", choices: [], many: false }));
  await heading(asked);
  expect(screen.getByText(before)).toBeInTheDocument();
  expect(screen.getByText(new RegExp(`^${after}`))).toBeInTheDocument();
});

test("own words are sent as they are, and a choice says that it is one", () => {
  const replies = QUESTIONS.map(start);
  expect(compose(QUESTIONS, replies)).toEqual({ text: "ok", changed: 0, missing: 0 });
  replies[0] = { ...replies[0]!, pick: OWN, own: " Staff and\nmanagers. " };
  replies[2] = { ...replies[2]!, pick: OWN };
  // An empty field of their own is no answer yet.
  expect(compose(QUESTIONS, replies)).toMatchObject({ text: "1: Staff and managers", missing: 1 });
});
