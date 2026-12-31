import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HashRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { TeamPage } from "../features/team/TeamPage";
import { around } from "./TableView";
import { Kit } from "./Kit";

const ASHA = {
  id: "7", email: "asha@example.com", name: "Asha Rao", role: "MEMBER", active: true, version: 3,
  added: "2026-11-05T09:00:00Z",
};
type Answer = (path: string, init?: RequestInit) => [number, unknown] | undefined;
let special: Answer;
let calls: [string, string, unknown][];

function server(path: string, init?: RequestInit) {
  const method = init?.method ?? "GET";
  calls.push([method, path, init?.body ? JSON.parse(String(init.body)) : undefined]);
  const usual: [number, unknown] =
    method === "GET"
      ? [200, { rows: [ASHA], found: 260, total: 260, page: 1, size: 25, counts: { all: 260, active: 250, off: 10 } }]
      : [204, undefined];
  const [status, body] = special(path, init) ?? usual;
  return Promise.resolve(new Response(body === undefined ? null : JSON.stringify(body), { status }));
}

function show() {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <Kit>
        <HashRouter>
          <TeamPage myEmail="me@example.com" />
        </HashRouter>
      </Kit>
    </QueryClientProvider>,
  );
  return userEvent.setup();
}

const sent = (method: string) => calls.filter(([how]) => how === method);
const field = (label: string) => screen.getByLabelText<HTMLInputElement>(label);

beforeEach(() => {
  window.location.hash = "#/team";
  calls = [];
  special = () => undefined;
  vi.stubGlobal("fetch", vi.fn(server));
});

async function openMenu(user: ReturnType<typeof userEvent.setup>, item: string) {
  await user.click(await screen.findByRole("button", { name: "More for Asha Rao" }));
  await user.click(screen.getByRole("menuitem", { name: item }));
}

describe("a list", () => {
  it("lets the server search, and keeps the choice in the address", async () => {
    const user = show();
    await user.type(await screen.findByRole("searchbox"), "asha");
    await waitFor(() => expect(calls.at(-1)?.[1]).toContain("search=asha"));
    // One question for the word, not one for each letter.
    expect(sent("GET").length).toBe(2);
    expect(window.location.hash).toContain("search=asha");
    await user.click(await screen.findByRole("button", { name: "Page 2" }));
    await waitFor(() => expect(calls.at(-1)?.[1]).toContain("page=2"));
    await user.click(screen.getByRole("button", { name: /Switched off/ }));
    await waitFor(() => expect(calls.at(-1)?.[1]).toContain("view=off"));
    expect(calls.at(-1)?.[1]).not.toContain("page=2");
  });

  it("says that it can't be shown, and comes back with Try again", async () => {
    let broken = true;
    special = () => (broken ? [503, "<html>"] : undefined);
    const user = show();
    await screen.findByText("This list can't be shown right now");
    broken = false;
    await user.click(screen.getByRole("button", { name: "Try again" }));
    await screen.findByText("asha@example.com");
  });

  it("keeps the rows when the next page doesn't load", async () => {
    special = (path) => (path.includes("page=2") ? [503, "<html>"] : undefined);
    const user = show();
    await user.click(await screen.findByRole("button", { name: "Page 2" }));
    await screen.findByText("This list may be out of date.");
    expect(screen.getByText("asha@example.com")).toBeTruthy();
  });

  it("offers a way out of a search that finds nothing", async () => {
    special = (path) =>
      path.includes("search=") ? [200, { rows: [], found: 0, total: 260, page: 1, size: 25, counts: {} }] : undefined;
    const user = show();
    await user.type(await screen.findByRole("searchbox"), "zz");
    await user.click(await screen.findByRole("button", { name: "Clear search and filters" }));
    await screen.findByText("asha@example.com");
    expect((screen.getByRole<HTMLInputElement>("searchbox")).value).toBe("");
  });

  it("shows the pages around this one", () => {
    expect(around(1, 5)).toEqual([1, 2, 3, 4, 5]);
    expect(around(50, 100)).toEqual([1, 49, 50, 51, 100]);
  });
});

describe("a form", () => {
  it("shows what the server refuses at its field, and keeps what was typed", async () => {
    special = (_, init) =>
      init?.method === "POST"
        ? [409, { detail: "This email address is taken.", fields: { email: "This email address is taken." } }]
        : undefined;
    const user = show();
    await user.click(await screen.findByRole("button", { name: "Add a person" }));
    await user.click(screen.getByRole("button", { name: "Add person" }));
    expect(screen.getByText("Name is missing.")).toBeTruthy();
    expect(sent("POST")).toEqual([]);
    await user.type(field("Name"), "Asha");
    expect(screen.queryByText("Name is missing.")).toBeNull();
    expect(document.activeElement).toBe(field("Name"));
    await user.type(field("Email"), "asha@example.com");
    await user.type(field("Temporary password"), "temporary words 1");
    await user.click(screen.getByRole("button", { name: "Add person" }));
    expect(await screen.findAllByText("This email address is taken.")).toHaveLength(1);
    await waitFor(() => expect(document.activeElement).toBe(field("Email")));
    expect(field("Name").value).toBe("Asha");
  });

  it("saves once for a double click", async () => {
    const user = show();
    await openMenu(user, "Change");
    await user.type(field("Name"), "!");
    await user.dblClick(screen.getByRole("button", { name: "Save" }));
    await screen.findByText("Saved");
    expect(sent("PUT")).toHaveLength(1);
  });

  it("asks before typed text is lost", async () => {
    const user = show();
    await openMenu(user, "Change");
    await user.type(field("Name"), "x");
    await user.keyboard("{Escape}");
    await user.click(screen.getByRole("button", { name: "Keep editing" }));
    expect(field("Name").value).toBe("Asha Raox");
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    await user.click(screen.getByRole("button", { name: "Leave" }));
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("lets the person choose when somebody else was faster", async () => {
    let first = true;
    special = (_, init) => {
      if (init?.method !== "PUT" || !first) return undefined;
      first = false;
      return [409, { detail: "Somebody else changed this in the meantime.", current: { ...ASHA, name: "Asha R.", version: 4 } }];
    };
    const user = show();
    await openMenu(user, "Change");
    await user.clear(field("Name"));
    await user.type(field("Name"), "Asha Kumari");
    await user.click(screen.getByRole("button", { name: "Save" }));
    expect(await screen.findByText("Name: Asha R.")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Keep what I typed" }));
    await user.click(screen.getByRole("button", { name: "Save" }));
    await screen.findByText("Saved");
    expect(sent("PUT").at(-1)?.[2]).toEqual({ name: "Asha Kumari", role: "MEMBER", version: 4 });
  });
});

describe("switching a person off", () => {
  it("asks first, does nothing when cancelled, and can be undone", async () => {
    const user = show();
    await openMenu(user, "Switch off");
    await user.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Cancel" }));
    expect(sent("POST")).toEqual([]);
    await openMenu(user, "Switch off");
    await user.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Switch off" }));
    await user.click(await screen.findByRole("button", { name: "Undo" }));
    await screen.findByText("Asha Rao can sign in again");
    expect(sent("POST").map(([, path]) => path)).toEqual(["/api/team/7/deactivate", "/api/team/7/activate"]);
  });
});
