/** What no agent has seen: things that go otherwise than in the prototype. */
import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { App } from "../App";

const NAME = "club-things";
const NOT_SAVED = /wasn't saved|not saved|no room|couldn't|didn't work/i;

function day(from: number): string {
  const at = new Date();
  at.setDate(at.getDate() + from);
  const two = (n: number) => String(n).padStart(2, "0");
  return `${at.getFullYear()}-${two(at.getMonth() + 1)}-${two(at.getDate())}`;
}
const lent = (who: string) => ({ id: `l-${who}`, who, from: day(-3), until: day(4), back: "" });
const thing = (id: string, name: string, loans: object[] = []) => ({ id, name, place: "Shed", note: "", loans });
type Thing = { name: string; loans: { who: string; back: string }[] };
const kept = () => JSON.parse(localStorage.getItem(NAME) ?? "[]") as Thing[];
const page = () => screen.getByRole("main");
const press = (name: string | RegExp) => screen.findByRole("button", { name });

function open(place: string, saved: unknown) {
  localStorage.setItem(NAME, typeof saved === "string" ? saved : JSON.stringify(saved));
  window.location.hash = place;
  render(<App />);
  return userEvent.setup();
}
/** Another tab of the same browser saves something. */
function elsewhere(things: object[]) {
  localStorage.setItem(NAME, JSON.stringify(things));
  act(() => void window.dispatchEvent(new StorageEvent("storage", { key: NAME })));
}
function full() {
  const save = Storage.prototype.setItem;
  vi.spyOn(Storage.prototype, "setItem").mockImplementation(function (this: Storage, name, text) {
    if (name.startsWith(NAME)) {
      throw new DOMException("full", "QuotaExceededError");
    }
    save.call(this, name, text);
  });
}
async function fill(user: ReturnType<typeof userEvent.setup>, values: Record<string, string>) {
  const form = within(await screen.findByRole("dialog"));
  for (const [label, value] of Object.entries(values)) {
    await user.type(form.getByLabelText(label), value);
  }
  return form;
}

beforeEach(() => {
  localStorage.clear();
  window.location.hash = "";
  vi.spyOn(console, "error").mockImplementation(() => undefined);
});
afterEach(() => vi.restoreAllMocks());

it("keeps what was typed when the browser is full, and doesn't say that it's added", async () => {
  const user = open("/", [thing("a", "Tent")]);
  await user.click(await press("Add a thing"));
  const form = await fill(user, { Name: "Big drum", Place: "Shed" });
  full();
  await user.click(form.getByRole("button", { name: "Add" }));
  expect((await screen.findAllByText(NOT_SAVED)).length).toBeGreaterThan(0);
  expect((form.getByLabelText("Name") as HTMLInputElement).value).toBe("Big drum");
  expect(screen.queryByText(/is added/i)).toBeNull();
});

it("says that taking back failed when the browser is full, and still shows it as lent", async () => {
  const user = open("/things/a", [thing("a", "Tent", [lent("Asha")])]);
  const button = await press("Take back");
  full();
  await user.click(button);
  expect((await screen.findAllByText(NOT_SAVED)).length).toBeGreaterThan(0);
  expect(screen.queryByRole("button", { name: "Lend" })).toBeNull();
  expect(screen.queryByText(/is back/i)).toBeNull();
});

it("adds one thing for a double click", async () => {
  const user = open("/", []);
  await user.click(await press("Add a thing"));
  const form = await fill(user, { Name: "Big drum", Place: "Shed" });
  await user.dblClick(form.getByRole("button", { name: "Add" }));
  await waitFor(() => expect(kept()).toHaveLength(1));
  await new Promise((done) => setTimeout(done, 50));
  expect(kept()).toHaveLength(1);
});

it("says at the field why a day that is over isn't taken, and keeps the name", async () => {
  const user = open("/things/a", [thing("a", "Tent")]);
  await user.click(await press("Lend"));
  const form = await fill(user, { Borrower: "Asha", "Back by": day(-2) });
  await user.click(form.getByRole("button", { name: "Lend it" }));
  const field = form.getByLabelText("Back by");
  expect(field.getAttribute("aria-invalid")).toBe("true");
  const why = document.getElementById(field.getAttribute("aria-describedby") ?? "");
  expect(why?.textContent).toMatch(/today/i);
  expect((form.getByLabelText("Borrower") as HTMLInputElement).value).toBe("Asha");
});

it("says when the saved list is broken instead of only looking empty", async () => {
  open("/", '[{"id":"a","na');
  expect((await screen.findAllByText(/can't be read/i)).length).toBeGreaterThan(0);
  expect(await press("Add a thing")).toBeTruthy();
});

it("opens with entries of a wrong form, and says so", async () => {
  open("/", [{ id: "a", name: "Tent" }]);
  expect((await screen.findAllByText(/can't be read/i)).length).toBeGreaterThan(0);
});

it("says on the page of one thing too that the saved list is broken", async () => {
  open("/things/a", "{");
  expect((await screen.findAllByText(/can't be read/i)).length).toBeGreaterThan(0);
});

it("says on the page of all loans too that the saved list is broken", async () => {
  open("/loans", "{");
  expect((await screen.findAllByText(/can't be read/i)).length).toBeGreaterThan(0);
});

it("says that a thing is gone, with a way back", async () => {
  open("/things/gone", [thing("a", "Tent")]);
  await waitFor(() => expect(page().textContent).toMatch(/gone|deleted|isn't|not found|doesn't|no longer|no such/i));
  const ways = [...within(page()).queryAllByRole("link"), ...within(page()).queryAllByRole("button")];
  expect(ways.some((one) => /things/i.test(one.textContent ?? ""))).toBe(true);
});

it("says that an address leads nowhere, with a way back", async () => {
  open("/nothing-like-this", [thing("a", "Tent")]);
  await waitFor(() => expect(page().textContent).toMatch(/isn't|not found|doesn't|no page|no such|nothing here/i));
  const ways = [...within(page()).queryAllByRole("link"), ...within(page()).queryAllByRole("button")];
  expect(ways.length).toBeGreaterThan(0);
});

it("doesn't break when another tab deletes the open thing", async () => {
  open("/things/a", [thing("a", "Tent")]);
  await press("Lend");
  elsewhere([]);
  await waitFor(() => expect(page().textContent).toMatch(/gone|deleted|isn't|not found|doesn't|no longer|no such/i));
  expect(screen.queryByRole("button", { name: "Lend" })).toBeNull();
});

it("doesn't lend a thing twice when another tab was faster", async () => {
  const user = open("/things/a", [thing("a", "Tent")]);
  await user.click(await press("Lend"));
  const form = await fill(user, { Borrower: "Ben", "Back by": day(5) });
  elsewhere([thing("a", "Tent", [lent("Asha")])]);
  const save = form.queryByRole("button", { name: "Lend it" });
  if (save?.isConnected) {
    await user.click(save);
  }
  await waitFor(() => expect(document.body.textContent).toContain("Asha"));
  expect(kept()[0]?.loans.filter((one) => !one.back).map((one) => one.who)).toEqual(["Asha"]);
  expect(screen.queryByText(/Ben has it/)).toBeNull();
});

it("cuts 500 things into pages and still finds one of them", async () => {
  const user = open("/", Array.from({ length: 500 }, (_, n) => thing(`t${n}`, `Lamp ${n + 1}`)));
  await screen.findByText("Lamp 1");
  expect(screen.getAllByRole("row").length).toBeLessThanOrEqual(101);
  await user.type(screen.getByRole("searchbox"), "lamp 437");
  expect(await screen.findByText("Lamp 437")).toBeTruthy();
});

it("cuts 1000 loans into pages", async () => {
  const loans = Array.from({ length: 1000 }, (_, n) => ({ id: `l${n}`, who: `Member ${n}`, from: day(-n - 5), until: day(-n - 1), back: day(-n - 2) }));
  open("/loans", [thing("a", "Tent", loans)]);
  await screen.findByText("Member 0");
  expect(screen.getAllByRole("row").length).toBeLessThanOrEqual(101);
});

it("asks before it deletes, and Cancel keeps the thing", async () => {
  const user = open("/things/a", [thing("a", "Tent")]);
  await user.click(await press("Delete"));
  expect(kept()).toHaveLength(1);
  await user.click(within(await screen.findByRole("dialog")).getByRole("button", { name: "Cancel" }));
  expect(kept()).toHaveLength(1);
});

it("works where the browser forbids saving, and says so", async () => {
  vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
    throw new DOMException("no", "SecurityError");
  });
  window.location.hash = "/";
  render(<App />);
  expect((await screen.findAllByText(/doesn't let the page save|can't save|not saved/i)).length).toBeGreaterThan(0);
});

it("refuses a name of only spaces", async () => {
  const user = open("/", []);
  await user.click(await press("Add a thing"));
  const form = await fill(user, { Name: "   ", Place: "Shed" });
  await user.click(form.getByRole("button", { name: "Add" }));
  expect(kept()).toHaveLength(0);
  expect(form.getByLabelText("Name").getAttribute("aria-invalid")).toBe("true");
});
