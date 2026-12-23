import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { SignInPage } from "./SignInPage";

function server(...answers: [number, unknown][]) {
  const fetch = vi.fn();
  for (const [status, body] of answers) {
    fetch.mockResolvedValueOnce(new Response(JSON.stringify(body), { status }));
  }
  vi.stubGlobal("fetch", fetch);
}

async function signIn() {
  const user = userEvent.setup();
  render(
    <QueryClientProvider client={new QueryClient()}>
      <SignInPage onDone={() => {}} />
    </QueryClientProvider>,
  );
  await user.type(screen.getByLabelText("Email"), "asha@example.com");
  await user.type(screen.getByLabelText("Password"), "a long test password");
  await user.click(screen.getByRole("button", { name: "Continue" }));
}

describe("signing in", () => {
  it("asks for the code after the password", async () => {
    server([200, { next: "CODE" }]);
    await signIn();
    expect(await screen.findByLabelText("Six-digit code from your app")).toBeDefined();
  });

  it("says when the password is wrong", async () => {
    server([401, { detail: "That is wrong, or the account is locked for a while." }]);
    await signIn();
    expect((await screen.findByRole("alert")).textContent).toContain("That is wrong");
  });
});
