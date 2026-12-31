import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HashRouter } from "react-router-dom";
import { beforeEach, expect, it, vi } from "vitest";
import type { Me, NewsLine } from "../api/types";
import { Kit } from "../kit/Kit";
import { ago } from "../kit/time";
import { Bell } from "./notifications/Bell";
import { ProfilePage } from "./profile/ProfilePage";

const ME: Me = { name: "Priya Nair", email: "priya@example.com", role: "ADMIN", photo: null, version: 2 };
const line = (id: number, seen: boolean, link = ""): NewsLine => ({
  id, seen, link, kind: "team", title: `News ${id}`, body: "", when: "2026-12-01T09:00:00Z",
});
let rows: NewsLine[];
let calls: string[];
let answers: Record<string, [number, unknown]>;

function server(path: string, init?: RequestInit) {
  const call = `${init?.method ?? "GET"} ${path}`;
  calls.push(call);
  if (call === "POST /api/notifications/seen" && !answers[call]) {
    rows = rows.map((row) => ({ ...row, seen: true }));
  }
  const usual = { fresh: rows.filter((r) => !r.seen).length, rows };
  const [status, body] = answers[call] ?? [200, usual];
  return Promise.resolve(new Response(JSON.stringify(body), { status }));
}

function show(what: React.ReactNode) {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <Kit>
        <HashRouter>{what}</HashRouter>
      </Kit>
    </QueryClientProvider>,
  );
  return userEvent.setup();
}

beforeEach(() => {
  window.location.hash = "#/";
  rows = [line(9, false, "/team"), line(8, false, "//elsewhere.example"), line(3, true)];
  calls = [];
  answers = {};
  vi.stubGlobal("fetch", vi.fn(server));
});

it("the bell keeps new ones apart, and marks what is on the screen as read", async () => {
  const user = show(<Bell />);
  await user.click(await screen.findByRole("button", { name: "Notifications, 2 new" }));
  expect(screen.getByRole("group", { name: "New" }).querySelectorAll("button")).toHaveLength(2);
  expect(screen.getByRole("group", { name: "Earlier" }).querySelectorAll("button")).toHaveLength(1);
  await user.click(screen.getByRole("button", { name: "Mark all as read" }));
  await screen.findByText("You have seen everything.");
  expect(vi.mocked(fetch).mock.calls.find(([path]) => path === "/api/notifications/seen")?.[1]?.body).toBe('{"upTo":9}');
});

it("a notification opens its page, but never another site", async () => {
  const user = show(<Bell />);
  await user.click(await screen.findByRole("button", { name: "Notifications, 2 new" }));
  await user.click(screen.getByRole("button", { name: /News 8/ }));
  expect(window.location.hash).toBe("#/");
  await user.click(screen.getByRole("button", { name: /^Notifications/ }));
  await user.click(screen.getByRole("button", { name: /News 9/ }));
  await waitFor(() => expect(window.location.hash).toBe("#/team"));
  expect(calls).toContain("POST /api/notifications/9/seen");
});

it("doesn't ask for news while nobody uses the page, so that the sign-in can end", async () => {
  vi.useFakeTimers();
  try {
    show(<Bell />);
    await vi.advanceTimersByTimeAsync(10 * 60_000);
    expect(calls).toHaveLength(1);
    window.dispatchEvent(new Event("pointerdown"));
    await vi.advanceTimersByTimeAsync(5 * 60_000);
    expect(calls).toHaveLength(2);
  } finally {
    vi.useRealTimers();
  }
});

it("asks for news also while somebody opens one page after the other", async () => {
  vi.useFakeTimers();
  try {
    show(<Bell />);
    await vi.advanceTimersByTimeAsync(100);
    for (let page = 0; page < 6; page += 1) {
      window.dispatchEvent(new Event("pointerdown"));
      act(() => void (window.location.hash = `#/things/${page}`));
      await act(() => vi.advanceTimersByTimeAsync(50_000));
    }
    expect(calls.length).toBeGreaterThanOrEqual(5);
  } finally {
    vi.useRealTimers();
  }
});

it("tries again to mark all as read, when that is what failed", async () => {
  answers["POST /api/notifications/seen"] = [500, {}];
  const user = show(<Bell />);
  await user.click(await screen.findByRole("button", { name: "Notifications, 2 new" }));
  await user.click(screen.getByRole("button", { name: "Mark all as read" }));
  await screen.findByText("That didn't work. Try again.");
  answers = {};
  await user.click(screen.getByRole("button", { name: "Try again" }));
  await screen.findByText("You have seen everything.");
  expect(screen.queryByText("That didn't work. Try again.")).toBeNull();
  expect(calls.filter((call) => call === "POST /api/notifications/seen")).toHaveLength(2);
});

it("says at the field that the password was wrong", async () => {
  answers["PUT /api/me/password"] = [400, { detail: "x", fields: { current: "This isn't your password." } }];
  const user = show(<ProfilePage me={ME} />);
  await user.click(screen.getByRole("button", { name: "Change password" }));
  await user.type(screen.getByLabelText("Your password now"), "wrong");
  await user.type(screen.getByLabelText("New password"), "a long new password");
  await user.click(screen.getAllByRole("button", { name: "Change password" }).at(-1)!);
  expect(await screen.findByText("This isn't your password.")).toBeTruthy();
});

it("refuses a file that is no photo in plain words, and sends nothing", async () => {
  vi.stubGlobal("createImageBitmap", vi.fn().mockRejectedValue(new Error("InvalidStateError")));
  const user = show(<ProfilePage me={ME} />);
  await user.upload(screen.getByLabelText("Upload a photo"), new File(["x"], "x.png", { type: "image/png" }));
  expect(await screen.findByText(/isn't a photo that works here/)).toBeTruthy();
  expect(calls).toEqual([]);
});

it("says how long ago something was, and never in the future", () => {
  const now = Date.parse("2026-12-30T12:00:00Z");
  expect(ago("2026-12-30T12:05:00Z", now)).toBe("just now");
  expect(ago("2026-12-30T09:30:00Z", now)).toBe("2 hours ago");
  expect(ago("2026-12-29T11:00:00Z", now)).toBe("yesterday");
});
