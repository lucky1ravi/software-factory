import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

const ADMIN = { email: "asha@example.com", name: "Asha", role: "ADMIN" };
let signedIn: typeof ADMIN | null;
let next: typeof ADMIN;

/** A small stand-in for the server that knows whether somebody is signed in. */
function server(path: string, init?: RequestInit) {
  const answer = (status: number, body?: unknown) =>
    Promise.resolve(new Response(body === undefined ? "" : JSON.stringify(body), { status }));
  if (path === "/api/sign-in/options") {
    return answer(200, { next: null, passwordReset: false, companySignIn: false });
  }
  if (path.startsWith("/api/sign-in/code") || path === "/api/sign-in/second-step") {
    signedIn = next;
    return answer(200, { recoveryCodes: [] });
  }
  if (path.startsWith("/api/sign-in")) {
    return answer(200, { next: "CODE" });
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
    return answer(200, { rows: [], found: 0, total: 0, page: 1, size: 25, counts: {} });
  }
  return init?.method === "POST" ? answer(201, {}) : answer(200, []);
}

async function typeAndLoseTheSignIn() {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <App />
    </QueryClientProvider>,
  );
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

describe("a sign-in that ends in the middle of work", () => {
  beforeEach(() => {
    window.location.hash = "";
    signedIn = ADMIN;
    next = ADMIN;
    vi.stubGlobal("fetch", vi.fn(server));
  });

  it("hides the page, and brings it back with the text", async () => {
    await typeAndLoseTheSignIn();
    await screen.findByText(/Your sign-in has ended/);
    expect(screen.queryByRole("heading", { name: "Team" })).toBeNull();
    await signIn();
    await screen.findByRole("heading", { name: "Team" });
    expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("Ravi Kumar");
  });

  it("shows nothing of it to somebody else", async () => {
    next = { email: "ben@example.com", name: "Ben", role: "ADMIN" };
    await typeAndLoseTheSignIn();
    await signIn();
    await screen.findByRole("button", { name: /^Account of Ben/ });
    expect(screen.queryByDisplayValue("Ravi Kumar")).toBeNull();
  });
});
