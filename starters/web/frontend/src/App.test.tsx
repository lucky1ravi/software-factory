import { QueryClientProvider } from "@tanstack/react-query";
import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { newQueries } from "./api/queries";
import { App } from "./App";

const ADMIN = { email: "asha@example.com", name: "Asha", role: "ADMIN" };
const BEN = { email: "ben@example.com", name: "Ben", role: "ADMIN" };
let signedIn: typeof ADMIN | null;
let next: typeof ADMIN;
/** What the sign-in asks for after the password, and what the right code brings. */
let step: string;
let codes: string[];
/** The calls that are lost, by their address. */
let lost: string[];
let keys: number;

const pause = (ms: number) => new Promise((end) => setTimeout(end, ms));

/** A small stand-in for the server that knows whether somebody is signed in. */
async function server(path: string, init?: RequestInit) {
  // As a real one, it needs a moment.
  await pause(5);
  const answer = (status: number, body?: unknown) =>
    new Response(body === undefined ? "" : JSON.stringify(body), { status });
  if (lost.includes(path)) {
    throw new TypeError("Failed to fetch");
  }
  if (path === "/api/sign-in/options") {
    return answer(200, { next: null, passwordReset: false, companySignIn: true });
  }
  if (path === "/api/sign-in/code-setup") {
    keys += 1;
    return answer(200, { secret: `KEY${keys}`, address: "otpauth://totp/x" });
  }
  if (path === "/api/sign-in/code") {
    signedIn = next;
    return answer(200, { recoveryCodes: codes });
  }
  if (path.startsWith("/api/sign-in")) {
    return answer(200, { next: step });
  }
  if (!signedIn) {
    return answer(401);
  }
  if (path === "/api/me") {
    return answer(200, signedIn);
  }
  if (path === "/api/notifications/latest") {
    return answer(200, { fresh: 0, rows: [] });
  }
  if (path.includes("/page")) {
    const who = `Colleague of ${signedIn.name}`;
    const rows = [{ id: 1, who, action: "added a user", subject: "x", when: "2026-12-01T09:00:00Z" }];
    return path.includes("/history")
      ? answer(200, { rows, found: 1, total: 1, page: 1, size: 25, counts: {} })
      : answer(200, { rows: [], found: 0, total: 0, page: 1, size: 25, counts: {} });
  }
  return init?.method === "POST" ? answer(201, {}) : answer(200, []);
}

function open() {
  const queries = newQueries();
  // Waiting for the second and third try would only make the tests slow.
  const usual = queries.getDefaultOptions();
  queries.setDefaultOptions({ ...usual, queries: { ...usual.queries, retry: false } });
  render(
    <QueryClientProvider client={queries}>
      <App />
    </QueryClientProvider>,
  );
}

/** The person looks into another app or another tab, and comes back. */
const awayAndBack = () =>
  act(async () => {
    window.dispatchEvent(new Event("visibilitychange"));
    await pause(60);
  });

async function typeAndLoseTheSignIn() {
  open();
  await userEvent.click(await screen.findByRole("link", { name: "Team" }));
  await userEvent.click(await screen.findByRole("button", { name: "Add a person" }));
  await userEvent.type(await screen.findByLabelText("Name"), "Ravi Kumar");
  await userEvent.type(screen.getByLabelText("Email"), "new@example.com");
  await userEvent.type(screen.getByLabelText("Temporary password"), "temporary words 3");
  signedIn = null;
  await userEvent.click(screen.getByRole("button", { name: "Add person" }));
}

async function signIn() {
  await screen.findByText(/Your sign-in has ended/);
  await userEvent.type(await screen.findByLabelText("Password"), "a long password");
  const emails = screen.getAllByLabelText("Email");
  await userEvent.type(emails[emails.length - 1]!, "asha@example.com");
  await userEvent.click(screen.getByRole("button", { name: "Continue" }));
  await userEvent.type(await screen.findByLabelText(/code/i), "123456");
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
}

beforeEach(() => {
  window.location.hash = "";
  signedIn = ADMIN;
  next = ADMIN;
  step = "CODE";
  codes = [];
  lost = [];
  keys = 0;
  vi.stubGlobal("fetch", vi.fn(server));
});

describe("a sign-in that ends in the middle of work", () => {
  it("hides the page, and brings it back with the text", async () => {
    await typeAndLoseTheSignIn();
    await screen.findByText(/Your sign-in has ended/);
    expect(screen.queryByRole("heading", { name: "Team" })).toBeNull();
    await signIn();
    await screen.findByRole("heading", { name: "Team" });
    expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("Ravi Kumar");
  });

  it("shows nothing of it to somebody else", async () => {
    next = BEN;
    await typeAndLoseTheSignIn();
    await signIn();
    await screen.findByRole("button", { name: /^Account of Ben/ });
    expect(screen.queryByDisplayValue("Ravi Kumar")).toBeNull();
  });

  it("keeps the text when the answer after the right code gets lost", async () => {
    await typeAndLoseTheSignIn();
    lost = ["/api/me"];
    await signIn();
    await screen.findByRole("heading", { name: "You are signed in" });
    await screen.findByText(/The app can't be reached/);
    expect(screen.queryByRole("heading", { name: "Team" })).toBeNull();
    lost = [];
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    await screen.findByRole("heading", { name: "Team" });
    expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("Ravi Kumar");
  });

  it("goes on by itself after signing in in another tab, also with the company's login", async () => {
    await typeAndLoseTheSignIn();
    const link = await screen.findByRole("link", { name: "Sign in with your company account" });
    // It leaves the page, and what was typed would be gone.
    expect(link.getAttribute("target")).toBe("_blank");
    await awayAndBack();
    screen.getByText(/Your sign-in has ended/);
    signedIn = ADMIN;
    await awayAndBack();
    await screen.findByRole("heading", { name: "Team" });
    expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("Ravi Kumar");
  });
});

describe("signing in while going to another app and back", () => {
  async function start() {
    signedIn = null;
    open();
    await userEvent.type(await screen.findByLabelText("Email"), "asha@example.com");
  }

  it("keeps what was typed", async () => {
    await start();
    await awayAndBack();
    expect(screen.getByLabelText<HTMLInputElement>("Email").value).toBe("asha@example.com");
  });

  it("keeps the key for the phone, and then the recovery codes until they are saved", async () => {
    step = "SET_UP_CODE";
    codes = ["AAAA-BBBB-CCCC-DDDD"];
    await start();
    await userEvent.type(screen.getByLabelText("Password"), "a long password{Enter}");
    await screen.findByText(/KEY1/);
    await awayAndBack();
    screen.getByText(/KEY1/);
    expect(keys).toBe(1);
    await userEvent.type(screen.getByLabelText(/code/i), "123456{Enter}");
    await screen.findByText("AAAA-BBBB-CCCC-DDDD");
    await awayAndBack();
    screen.getByText("AAAA-BBBB-CCCC-DDDD");
    await userEvent.click(screen.getByRole("button", { name: "I have saved them" }));
    await screen.findByRole("button", { name: /^Account of Asha/ });
  });
});

it("shows nothing of the first person when another tab signed somebody else in", async () => {
  open();
  await userEvent.click(await screen.findByRole("link", { name: "History" }));
  await screen.findByText("Colleague of Asha");
  signedIn = BEN;
  // Even when the list of the second person doesn't come.
  lost = ["/api/history/page?sort=WHEN&down=true&size=25&view=all"];
  await awayAndBack();
  await screen.findByRole("button", { name: /^Account of Ben/ });
  await screen.findByText("This list can't be shown right now");
  expect(screen.queryByText("Colleague of Asha")).toBeNull();
});

it("looks again when nobody knows whether a change was saved", async () => {
  open();
  await userEvent.click(await screen.findByRole("link", { name: "Team" }));
  await userEvent.click(await screen.findByRole("button", { name: "Add a person" }));
  await userEvent.type(await screen.findByLabelText("Name"), "Ravi Kumar");
  await userEvent.type(screen.getByLabelText("Email"), "new@example.com");
  await userEvent.type(screen.getByLabelText("Temporary password"), "temporary words 3");
  const lists = () => vi.mocked(fetch).mock.calls.filter(([path]) => String(path).startsWith("/api/team/page"));
  const before = lists().length;
  lost = ["/api/team"];
  await userEvent.click(screen.getByRole("button", { name: "Add person" }));
  await screen.findByText(/we can't tell whether this was saved/);
  await waitFor(() => expect(lists().length).toBeGreaterThan(before));
});
