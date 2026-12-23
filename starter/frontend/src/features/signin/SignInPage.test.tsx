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

async function signIn(onDone: () => void = () => {}) {
  const user = userEvent.setup();
  render(
    <QueryClientProvider client={new QueryClient()}>
      <SignInPage onDone={onDone} />
    </QueryClientProvider>,
  );
  await user.type(screen.getByLabelText("Email"), "asha@example.com");
  await user.type(screen.getByLabelText("Password"), "a long test password");
  await user.click(screen.getByRole("button", { name: "Continue" }));
  return user;
}

describe("signing in", () => {
  it("asks for the code after the password", async () => {
    server([200, { next: "CODE" }]);
    await signIn();
    expect(await screen.findByLabelText("Six-digit code from your app")).toBeDefined();
  });

  it("leads from a recovery code to setting up the new phone", async () => {
    server(
      [200, { next: "CODE" }],
      [200, { next: "SET_UP_CODE" }],
      [200, { secret: "ABC234", address: "otpauth://totp/x?secret=ABC234" }],
    );
    const user = await signIn();
    await user.click(await screen.findByRole("button", { name: "I don't have my phone" }));
    await user.type(screen.getByLabelText("Recovery code"), "AAAA-BBBB-CCCC-DDDD");
    await user.click(screen.getByRole("button", { name: "Use this code" }));
    expect(await screen.findByText(/Or type this key/)).toBeDefined();
  });

  it("shows new recovery codes once, before going on", async () => {
    const done = vi.fn();
    server([200, { next: "CODE" }], [200, { recoveryCodes: ["AAAA-BBBB-CCCC-DDDD"] }]);
    const user = await signIn(done);
    await user.type(await screen.findByLabelText("Six-digit code from your app"), "123456");
    await user.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByText("AAAA-BBBB-CCCC-DDDD")).toBeDefined();
    expect(done).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "I have saved them" }));
    expect(done).toHaveBeenCalled();
  });

  it("says when the password is wrong", async () => {
    server([401, { detail: "That is wrong, or the account is locked for a while." }]);
    await signIn();
    expect((await screen.findByRole("alert")).textContent).toContain("That is wrong");
  });
});
