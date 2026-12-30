import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import type { Detail } from "../api/types";
import { documentsLink, productLink, reviewLink, runLink } from "../router";
import { DETAIL, goTo, heading, homeOf, openApp, press, SUMMARY, talk, viewOf } from "./openApp";

const RUN = `/api/runs/${SUMMARY.id}`;
const open = (hash: string, detail: Detail = DETAIL, more: Record<string, unknown> = {}) =>
  openApp(hash, { [RUN]: viewOf(detail), "/api/home": homeOf(detail.summary), ...more });

/** From now on the server doesn't answer when it is asked for this. */
function silent(path: string) {
  const usual = window.fetch;
  vi.stubGlobal("fetch", vi.fn((asked: string, init?: RequestInit) => (asked === path ? new Promise<Response>(() => undefined) : usual(asked, init))));
}

const menu = () => within(screen.getByRole("navigation", { name: "Main" }));
const trail = () => within(screen.getByRole("navigation", { name: "Where you are" })).getAllByRole("link");

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
});
afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

test("the menu gets small and large again, and stays as the person left it", async () => {
  const first = open("#/");
  await heading("One thing needs you");
  // A window of this size starts with the small one. Every picture still has its name.
  const button = menu().getByRole("button", { name: "Show the whole menu (Ctrl+B)" });
  expect(button).toHaveAttribute("aria-expanded", "false");
  for (const name of ["Requests", "Products", "Lessons", "Money", "Daily report", "Alerts", "Teams", "Agents", "AI providers"]) {
    expect(menu().getByRole("link", { name }).querySelector("svg")).not.toBeNull();
  }
  // It stays the same button, so the mouse and the keyboard are still on it for the way back.
  for (const now of ["Make the menu small (Ctrl+B)", "Show the whole menu (Ctrl+B)"]) {
    await userEvent.click(button);
    expect(button).toHaveAccessibleName(now);
  }
  await userEvent.keyboard("{Enter}");
  expect(menu().getByRole("button", { name: "Make the menu small (Ctrl+B)" })).toHaveAttribute("aria-expanded", "true");
  first.unmount();
  open("#/");
  await heading("One thing needs you");
  expect(screen.getByRole("button", { name: "Make the menu small (Ctrl+B)" })).toBeInTheDocument();
  await userEvent.keyboard("{Control>}b{/Control}");
  expect(screen.getByRole("button", { name: "Show the whole menu (Ctrl+B)" })).toBeInTheDocument();
});

test("the menu shows where a person is and how much waits for them", async () => {
  open("#/");
  await heading("One thing needs you");
  expect(menu().getByRole("link", { name: /^Today/ })).toHaveAttribute("aria-current", "page");
  expect(menu().getByRole("link", { name: /^Today/ })).toHaveTextContent("1 waits for you");
  await goTo("To-do list");
  await heading("To-do list");
  // A request belongs to the page that led to it.
  expect(menu().getByRole("link", { name: /^Today/ })).toHaveAttribute("aria-current", "page");
});

test("whoever signed in can sign out, also in a small menu and when nothing can be read", async () => {
  const setup = { "/api/setup": { ready: true, problem: "", web: true } };
  const first = open("#/", DETAIL, setup);
  await heading("One thing needs you");
  expect(menu().getByRole("button", { name: "Sign out" })).toBeInTheDocument();
  await press("Show the whole menu (Ctrl+B)");
  expect(menu().getByRole("button", { name: "Sign out" })).toBeInTheDocument();
  first.unmount();
  openApp("#/", { ...setup, "/api/home": undefined });
  const usual = window.fetch;
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) =>
    path === "/api/home" ? new Response(JSON.stringify({ error: "GitHub doesn't answer." }), { status: 502 }) : usual(path, init),
  ));
  await userEvent.click(await screen.findByRole("button", { name: "Sign out" }));
});

test("what waits for a person is read before they open it", async () => {
  const others = homeOf(SUMMARY, { ...SUMMARY, id: "0013-y", title: "Rates", needs_you: false, waiting: null });
  const { asked } = open("#/", DETAIL, { "/api/home": others });
  await heading("One thing needs you");
  await waitFor(() => expect(asked()).toContain(RUN));
  // Only that. The others may never be opened.
  expect(asked()).not.toContain("/api/runs/0013-y");
  silent(RUN);
  await goTo("To-do list");
  await heading("To-do list");
  expect(screen.getByRole("button", { name: "Approve gate 1" })).toBeInTheDocument();
});

test("a request has its name and its parts while the rest of it is read", async () => {
  open(reviewLink(SUMMARY.id));
  silent(RUN);
  await screen.findByText("Reading from the factory…");
  await waitFor(() => expect(trail().map((link) => link.textContent)).toEqual(["Requests", "To-do list"]));
  const parts = within(screen.getByRole("navigation", { name: "Parts of this request" }));
  expect(parts.getAllByRole("link").map((link) => link.textContent)).toEqual(["Overview", "Review", "Documents"]);
  expect(parts.getByRole("link", { name: "Review" })).toHaveAttribute("aria-current", "page");
});

test("a decision isn't called sent any longer than the factory needs", async () => {
  const first = open(runLink(SUMMARY.id));
  await press("Approve gate 1");
  await screen.findByRole("heading", { name: "Your part is done" });
  // The first of two approvals: the gate still waits, and the page says why.
  const said = "@sam approved Gate 1. A second person has to approve it too.";
  await first.moveOn({ [RUN]: viewOf(DETAIL, talk("/approve gate-1", said)) });
  expect(await screen.findByRole("note")).toHaveTextContent(said);
  expect(screen.getByRole("button", { name: "Approve gate 1" })).toBeEnabled();
  // While the factory works on it, for example on the merge, nobody is asked again.
  await first.moveOn({ "/api/home": { ...homeOf(SUMMARY), busy: [12] } });
  await screen.findByRole("heading", { name: "Your part is done" });
  expect(screen.queryByRole("note")).toBeNull();
  first.unmount();
  // Nothing comes back at all, so after some minutes the page asks again.
  const second = open(runLink(SUMMARY.id));
  await press("Approve gate 1");
  await screen.findByRole("heading", { name: "Your part is done" });
  const later = Date.now() + 4 * 60_000;
  vi.spyOn(Date, "now").mockImplementation(() => later);
  await second.moveOn({ [RUN]: viewOf({ ...DETAIL, seen: "def" }) });
  expect(await screen.findByRole("button", { name: "Approve gate 1" })).toBeEnabled();
  expect(screen.queryByRole("note")).toBeNull();
});

test("the way back leads to where a person came from", async () => {
  const product = { name: "shop", open: 1, finished: 0, needsYou: 1, fixes: 0, next: null, lastActivity: "", spentUsd: 2 };
  open(productLink("shop"), DETAIL, { "/api/products": [product], "/api/runs": { rows: [SUMMARY], total: 1, page: 1 } });
  await heading("shop");
  await goTo("To-do list");
  await heading("To-do list");
  expect(trail().map((one) => [one.textContent, one.getAttribute("href")])).toEqual([["shop", "#/products/shop"], ["To-do list", "#/run/0012-x"]]);
  // It is the same on every part of the request.
  await goTo(/^Documents/);
  expect(trail()[0]).toHaveTextContent("shop");
});

test("somebody who opens a request from an e-mail gets back to all requests", async () => {
  open(runLink(SUMMARY.id));
  await heading("To-do list");
  expect(trail().map((one) => one.getAttribute("href"))).toEqual(["#/requests", "#/run/0012-x"]);
});

const DOCUMENTS = [
  { name: "02-prd.md", title: "Requirements", group: "Scope", new: true },
  { name: "03-spec-review.md", title: "Review of the requirements", group: "Scope", new: false },
];
const FILE = { name: "02-prd.md", kind: "markdown", content: "# Requirements\n\n## Goal\n\nWords\n\n## Users\n\nWords\n\n## Data\n\nWords", control: [] };

test("a document has the page for itself once its list is hidden", async () => {
  open(documentsLink(SUMMARY.id), { ...DETAIL, documents: DOCUMENTS }, { [`${RUN}/file`]: FILE });
  await heading("Requirements");
  expect(screen.getByRole("navigation", { name: "Documents" })).toBeInTheDocument();
  const button = screen.getByRole("button", { name: "Hide the list" });
  await userEvent.click(button);
  expect(screen.queryByRole("navigation", { name: "Documents" })).toBeNull();
  // It is still the same button, in the same place, so another click brings the list back.
  expect(button).toHaveAccessibleName("Show the list");
  await userEvent.click(button);
  expect(screen.getByRole("navigation", { name: "Documents" })).toBeInTheDocument();
  await userEvent.click(button);
  expect(button).toHaveAttribute("aria-expanded", "false");
  // One leads to the next, so nobody needs the list to read on.
  await goTo(/^Next:/);
  await heading("Review of the requirements");
  expect(screen.getByRole("link", { name: /^Previous:/ })).toHaveTextContent("Requirements");
  expect(screen.queryByRole("navigation", { name: "Documents" })).toBeNull();
});

test("a long document has its contents beside it", async () => {
  open(runLink(SUMMARY.id, "02-prd.md"), { ...DETAIL, documents: DOCUMENTS }, { [`${RUN}/file`]: FILE });
  await heading("Requirements");
  const contents = await screen.findByRole("navigation", { name: "Contents" });
  expect(within(contents).getAllByRole("button").map((one) => one.textContent)).toEqual(["Goal", "Users", "Data"]);
});

test("a picture of the prototype has a name, although the list doesn't have it", async () => {
  const picture = { name: "prototype/pictures/home-phone.png", title: "Home, on a phone", group: "Prototype", new: true };
  open(runLink(SUMMARY.id, picture.name), { ...DETAIL, documents: [...DOCUMENTS, picture] }, { [`${RUN}/file`]: { name: picture.name, kind: "image", content: "data:image/png;base64,", control: [] } });
  await heading("Home, on a phone");
  expect(document.title).toContain("Home, on a phone");
  expect(within(screen.getByRole("navigation", { name: "Documents" })).queryByText("Home, on a phone")).toBeNull();
});

test("a request without a document says so", async () => {
  open(documentsLink(SUMMARY.id));
  await heading("Documents");
  expect(screen.getByText(/There is nothing to read yet/)).toBeInTheDocument();
});

test("the activity can be put away, and stays away", async () => {
  const first = open(runLink(SUMMARY.id));
  await heading("To-do list");
  expect(screen.getByRole("complementary", { name: "Activity" })).toBeInTheDocument();
  await press("Hide the activity");
  expect(screen.queryByRole("complementary", { name: "Activity" })).toBeNull();
  first.unmount();
  open(runLink(SUMMARY.id));
  await heading("To-do list");
  expect(screen.queryByRole("complementary", { name: "Activity" })).toBeNull();
});

test("what is done now and then stands behind one button", async () => {
  const { sent } = open(runLink(SUMMARY.id));
  await press("More for this request");
  await press("Set the money limit");
  const box = within(screen.getByRole("dialog", { name: "Set the money limit" }));
  await userEvent.type(box.getByRole("spinbutton"), "60");
  await userEvent.click(box.getByRole("button", { name: "Set the limit" }));
  expect(await box.findByRole("status")).toHaveTextContent("Sent.");
  expect(sent()).toMatchObject({ command: "limit", text: "60" });
  await userEvent.click(box.getAllByRole("button", { name: "Close" })[0]!);
  // A new limit decides nothing, so the gate still waits.
  expect(screen.getByRole("button", { name: "Approve gate 1" })).toBeInTheDocument();
});

test("a request that can't be read says why, and leads on", async () => {
  openApp(runLink("0099-gone"), {});
  vi.stubGlobal("fetch", vi.fn(async (path: string) =>
    path.startsWith("/api/runs/") ? new Response(JSON.stringify({ error: "There is no such run." }), { status: 404 }) : new Response(JSON.stringify(path === "/api/setup" ? { ready: true, problem: "", web: false } : path === "/api/home" ? homeOf() : [])),
  ));
  await heading("This request can't be shown");
  expect(screen.getByText("There is no such run.")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Go to Today" })).toHaveAttribute("href", "#/");
});

test("somebody who comes back signs in with one field, and the first time the steps are open", async () => {
  const first = openApp("#/", { "/api/setup": { ready: false, problem: "This key has run out.", web: true } });
  await heading("Sign in to your factory");
  expect(screen.getByRole("alert")).toHaveTextContent("This key has run out.");
  expect(screen.getByText("No key yet? Make one on GitHub").closest("details")).not.toHaveAttribute("open");
  await userEvent.type(screen.getByLabelText("Key"), "abc");
  await press("Sign in");
  expect(first.sent()).toEqual({ token: "abc" });
  first.unmount();
  openApp("#/", { "/api/setup": { ready: false, problem: "", web: false } });
  await heading("Connect the app to your factory");
  expect(screen.getByText("No key yet? Make one on GitHub").closest("details")).toHaveAttribute("open");
});
