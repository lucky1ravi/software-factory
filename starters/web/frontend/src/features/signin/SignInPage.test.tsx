import { QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { newQueries } from "../../api/queries";
import { SignInPage } from "./SignInPage";

const PASSWORD_ONLY = { passwordReset: false, companySignIn: false, next: null };

/** Answers in order. What the sign-in screen offers is asked for apart from these. */
function server(...answers: [number, unknown][]) {
  serverOffering(PASSWORD_ONLY, ...answers);
}

function serverOffering(offered: object, ...answers: [number, unknown][]) {
  const waiting = [...answers];
  const fetch = vi.fn((path: string) => {
    const [status, body] =
      path === "/api/sign-in/options" ? [200, offered] : (waiting.shift() ?? [500, {}]);
    return Promise.resolve(new Response(status === 204 ? null : JSON.stringify(body), { status }));
  });
  vi.stubGlobal("fetch", fetch);
}

function show(onDone: () => void = () => {}) {
  render(
    <QueryClientProvider client={newQueries()}>
      <SignInPage onDone={onDone} onCodes={() => undefined} />
    </QueryClientProvider>,
  );
  return userEvent.setup();
}

async function signIn(onDone: () => void = () => {}) {
  const user = show(onDone);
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

  it("offers no link or company sign-in unless the server has them", async () => {
    server();
    show();
    await screen.findByLabelText("Email");
    expect(screen.queryByRole("button", { name: "Forgot your password?" })).toBeNull();
    expect(screen.queryByRole("link", { name: "Sign in with your company account" })).toBeNull();
  });

  it("sends a link for a forgotten password", async () => {
    serverOffering({ ...PASSWORD_ONLY, passwordReset: true }, [204, null]);
    const user = show();
    await user.click(await screen.findByRole("button", { name: "Forgot your password?" }));
    await user.type(screen.getByLabelText("Email"), "asha@example.com");
    await user.click(screen.getByRole("button", { name: "Send the link" }));
    expect((await screen.findByRole("status")).textContent).toContain("a link is on its way");
  });

  it("leads back to the password when the code was asked for too long ago", async () => {
    server([200, { next: "CODE" }], [401, { detail: "Sign in with your password again." }]);
    const user = await signIn();
    await user.type(await screen.findByLabelText("Six-digit code from your app"), "123456{Enter}");
    await screen.findByText("Sign in with your password again.");
    await user.click(screen.getByRole("button", { name: "Start again" }));
    screen.getByLabelText("Password");
  });

  it("says when it doesn't know which ways in there are", async () => {
    let works = false;
    vi.stubGlobal(
      "fetch",
      vi.fn(() => Promise.resolve(new Response(works ? JSON.stringify({ ...PASSWORD_ONLY, companySignIn: true }) : "", { status: works ? 200 : 404 }))),
    );
    const user = show();
    await screen.findByRole("alert");
    works = true;
    await user.click(screen.getByRole("button", { name: "Try again" }));
    await screen.findByRole("link", { name: "Sign in with your company account" });
  });

  it("goes on with the code after the company sign-in", async () => {
    serverOffering({ ...PASSWORD_ONLY, companySignIn: true, next: "CODE" });
    show();
    expect(await screen.findByLabelText("Six-digit code from your app")).toBeDefined();
  });

  it("says when the password is wrong", async () => {
    server([401, { detail: "That is wrong, or the account is locked for a while." }]);
    await signIn();
    expect((await screen.findByRole("alert")).textContent).toContain("That is wrong");
  });
});
