/** What no agent has seen: screens where something goes otherwise than in the prototype. */
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";
import { App } from "../App";

interface Item {
  id: string;
  number: string;
  name: string;
  kind: string;
  note: string;
  version: number;
  holderId: string | null;
  holder: string | null;
}
const TEAM = [
  { id: "p1", email: "asha@example.com", name: "Asha Rao", role: "ADMIN", active: true },
  { id: "p2", email: "ben@example.com", name: "Ben Okafor", role: "MEMBER", active: true },
];
const item = (id: string, number: string, name: string, holder: (typeof TEAM)[number] | null = null): Item => ({
  id, number, name, kind: "LAPTOP", note: "", version: 0, holderId: holder?.id ?? null, holder: holder?.name ?? null,
});
/** How often items were given out, in each month of 2026. */
const GIVEN = [3, 5, 2, 6, 4, 7, 1, 8, 5, 9, 6, 11];
const LOANS = [
  { id: "l2", holder: "Ben Okafor", from: "2026-11-02T09:00:00Z", until: null },
  { id: "l1", holder: "Asha Rao", from: "2026-03-10T09:00:00Z", until: "2026-10-30T15:00:00Z" },
];
let me: (typeof TEAM)[number];
let items: Item[];
let calls: { call: string; body: Record<string, unknown> }[];
/** What the server answers instead, by call. */
let instead: Record<string, [number, unknown]>;

/** A small stand-in for the server, with the calls of the design. */
function server(path: string, init?: RequestInit): Promise<Response> {
  const method = init?.method ?? "GET";
  const [address = "", asked = ""] = path.split("?");
  const answer = (status: number, body?: unknown) =>
    Promise.resolve(new Response(body === undefined ? null : JSON.stringify(body), { status }));
  const body = typeof init?.body === "string" ? (JSON.parse(init.body) as Record<string, unknown>) : {};
  calls.push({ call: `${method} ${address}`, body });
  const page = (rows: unknown[]) =>
    answer(200, { rows, found: rows.length, total: rows.length, page: 1, size: 25, counts: { all: rows.length, free: 0, out: 0 } });
  const [, , , id, what] = address.split("/");
  const one = items.find((i) => i.id === id);
  const other = instead[`${method} ${address}`];
  if (other) {
    return other[0] === 0 ? Promise.reject(new TypeError("Failed to fetch")) : answer(...other);
  }
  if (address === "/api/me") {
    return answer(200, { ...me, photo: null, version: 0 });
  }
  if (address === "/api/notifications/latest") {
    return answer(200, { fresh: 0, rows: [] });
  }
  if (address === "/api/team") {
    return answer(200, TEAM);
  }
  if (address === "/api/me/equipment") {
    return page(items.filter((i) => i.holderId === me.id));
  }
  if (address === "/api/equipment/page") {
    const search = (new URLSearchParams(asked).get("search") ?? "").toLowerCase();
    return page(items.filter((i) => `${i.number} ${i.name} ${i.holder ?? ""}`.toLowerCase().includes(search)));
  }
  if (method === "POST" && address === "/api/equipment") {
    items = [...items, { ...item(`n${items.length}`, "", ""), ...body }];
    return answer(201, { id: `n${items.length - 1}` });
  }
  if (address === "/api/equipment/overview") {
    return answer(200, { all: 43, out: 26, months: GIVEN.map((given, n) => ({ month: `2026-${String(n + 1).padStart(2, "0")}`, given })) });
  }
  if (what === "history" && one) {
    return page(LOANS);
  }
  if (address.startsWith("/api/equipment/")) {
    if (!one) {
      return answer(404, { detail: "This item isn't there any more." });
    }
    if (method === "PUT") {
      Object.assign(one, body, { version: one.version + 1 });
    } else if (what === "give") {
      const person = TEAM.find((p) => p.id === body.userId);
      Object.assign(one, { holderId: person?.id, holder: person?.name, version: one.version + 1 });
    } else if (what === "take-back") {
      Object.assign(one, { holderId: null, holder: null, version: one.version + 1 });
    }
    return method === "POST" ? answer(204) : answer(200, one);
  }
  return address.includes("/page") ? page([]) : answer(200, []);
}

function open(place: string, things: Item[]) {
  items = things;
  window.location.hash = place;
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <App />
    </QueryClientProvider>,
  );
  return userEvent.setup();
}
const press = (name: string | RegExp) => screen.findByRole("button", { name });
const panel = async () => within(await screen.findByRole("dialog"));
const sent = (call: string) => calls.filter((one) => one.call === call);
const laptop = () => item("a", "EQ-1", "ThinkPad 14");
async function typeAnItem(user: ReturnType<typeof userEvent.setup>) {
  await user.click(await screen.findByRole("button", { name: "Add an item" }));
  const form = await panel();
  await user.type(form.getByLabelText("Number"), "EQ-7");
  await user.type(form.getByLabelText("Name"), "Pixel 9");
  return form;
}
const typed = (form: Awaited<ReturnType<typeof panel>>, label: string) =>
  (form.getByLabelText(label) as HTMLInputElement).value;

beforeEach(() => {
  me = TEAM[0]!;
  calls = [];
  instead = {};
  vi.stubGlobal("fetch", vi.fn(server));
});

it("starts an admin where the prototype starts, without the starter's Home", async () => {
  open("/", [laptop()]);
  expect(await screen.findByRole("heading", { level: 1, name: "Equipment" })).toBeTruthy();
  expect(screen.queryByRole("link", { name: "Home" })).toBeNull();
  expect(screen.getByRole("link", { name: "Team" })).toBeTruthy();
});

it("starts a member at their own items", async () => {
  me = TEAM[1]!;
  open("/", [laptop()]);
  expect(await screen.findByRole("heading", { level: 1, name: "My equipment" })).toBeTruthy();
});

it("keeps what was typed when the server is down, and doesn't say that it's added", async () => {
  const user = open("/equipment", [laptop()]);
  const form = await typeAnItem(user);
  instead["POST /api/equipment"] = [503, "<html>Service Unavailable</html>"];
  await user.click(form.getByRole("button", { name: "Add" }));
  expect((await screen.findAllByText(/isn't available|try again/i)).length).toBeGreaterThan(0);
  expect(typed(form, "Name")).toBe("Pixel 9");
  expect(screen.queryByText(/is added/)).toBeNull();
});

it("shows at the field that a number is taken", async () => {
  const user = open("/equipment", [laptop()]);
  const form = await typeAnItem(user);
  const words = "This number is taken.";
  instead["POST /api/equipment"] = [409, { detail: words, fields: { number: words } }];
  await user.click(form.getByRole("button", { name: "Add" }));
  await waitFor(() => expect(form.getByLabelText("Number").getAttribute("aria-invalid")).toBe("true"));
  expect(typed(form, "Number")).toBe("EQ-7");
});

it("saves once after a double click", async () => {
  const user = open("/equipment", [laptop()]);
  const form = await typeAnItem(user);
  await user.dblClick(form.getByRole("button", { name: "Add" }));
  await screen.findByText(/is added/);
  expect(sent("POST /api/equipment")).toHaveLength(1);
});

it("says that the list couldn't be loaded, instead of showing an empty one", async () => {
  instead["GET /api/equipment/page"] = [500, { detail: "Internal Server Error" }];
  open("/equipment", []);
  expect(await press(/try again/i)).toBeTruthy();
  expect(screen.queryByText(/no equipment yet/i)).toBeNull();
});

it("lets the person choose when somebody else changed the item meanwhile", async () => {
  const user = open("/equipment/a", [laptop()]);
  await user.click(await press("Edit"));
  const form = await panel();
  await user.clear(form.getByLabelText("Name"));
  await user.type(form.getByLabelText("Name"), "My name");
  instead["PUT /api/equipment/a"] = [
    409, { detail: "Somebody else changed this in the meantime.", current: { ...laptop(), name: "Their name", version: 5 } },
  ];
  await user.click(form.getByRole("button", { name: "Save" }));
  expect((await screen.findAllByText(/Their name/)).length).toBeGreaterThan(0);
  expect(typed(form, "Name")).toBe("My name");
});

it("says that taking back failed, and still shows who has it", async () => {
  const user = open("/equipment/a", [item("a", "EQ-1", "ThinkPad 14", TEAM[1])]);
  await screen.findByRole("heading", { level: 1, name: /ThinkPad 14/ });
  instead["POST /api/equipment/a/take-back"] = [503, "<html></html>"];
  await user.click(await press("Take back"));
  expect((await screen.findAllByText(/isn't available|didn't work|try again/i)).length).toBeGreaterThan(0);
  expect(await press("Take back")).toBeTruthy();
  expect(screen.getAllByText(/Ben Okafor/).length).toBeGreaterThan(0);
});

it("says that an item isn't there any more, and leads back to the list", async () => {
  const user = open("/equipment/gone", [laptop()]);
  const main = await screen.findByRole("main");
  await waitFor(() => expect(main.textContent).toMatch(/isn't there|there is no|doesn't exist|no longer|not found/i));
  const back = within(main).queryAllByRole("link").concat(within(main).queryAllByRole("button"));
  await user.click(back.find((one) => /equipment|list/i.test(one.textContent ?? ""))!);
  expect(await screen.findByText("EQ-1")).toBeTruthy();
});

it("shows a member no list of the whole company, also at its address", async () => {
  me = TEAM[1]!;
  instead["GET /api/equipment/page"] = [403, { detail: "Forbidden" }];
  open("/equipment", [laptop()]);
  // Whoever has only one page may have no menu at all, as in the prototype.
  await screen.findByRole("button", { name: /^Account of/ });
  await waitFor(() => expect(screen.getByRole("main").textContent).not.toBe(""));
  expect(screen.queryByRole("link", { name: "Equipment" })).toBeNull();
  expect(screen.queryByText("EQ-1")).toBeNull();
  expect(screen.queryByRole("button", { name: "Add an item" })).toBeNull();
});

it("says so when the people can't be loaded, and gives nothing out", async () => {
  instead["GET /api/team"] = [500, undefined];
  const user = open("/equipment/a", [laptop()]);
  await user.click(await press("Give out"));
  expect((await screen.findAllByText(/couldn't|can't|didn't work|try again/i)).length).toBeGreaterThan(0);
  expect(sent("POST /api/equipment/a/give")).toHaveLength(0);
});

it("shows no numbers when they can't be loaded, and says so", async () => {
  instead["GET /api/equipment/overview"] = [503, "<html></html>"];
  open("/overview", []);
  expect((await screen.findAllByRole("button", { name: /try again/i })).length).toBeGreaterThan(0);
  expect((await screen.findByRole("main")).textContent).not.toMatch(/\d|NaN|undefined/);
});

it("gives the numbers of the chart as a table too", async () => {
  const user = open("/overview", []);
  await user.click(await press(/as a table/i));
  const rows = within(await screen.findByRole("main")).getAllByRole("row").slice(1);
  expect(rows.map((row) => within(row).getAllByRole("cell").at(-1)?.textContent)).toEqual(GIVEN.map(String));
});

it("opens who had an item at an address of its own", async () => {
  open("/equipment/a/history", [laptop()]);
  const part = await screen.findByRole("link", { name: /Who had it/ });
  expect(part.getAttribute("aria-current")).toBe("page");
  expect(await screen.findByText("Ben Okafor")).toBeTruthy();
  expect(screen.getByRole("heading", { level: 1, name: /ThinkPad 14/ })).toBeTruthy();
});

it("keeps the item and the way back to it when only its history fails", async () => {
  instead["GET /api/equipment/a/history"] = [500, undefined];
  open("/equipment/a/history", [laptop()]);
  expect(await press(/try again/i)).toBeTruthy();
  expect(screen.getByRole("heading", { level: 1, name: /ThinkPad 14/ })).toBeTruthy();
  expect(screen.getByRole("link", { name: /Details/ })).toBeTruthy();
  expect(await press("Edit")).toBeTruthy();
});
