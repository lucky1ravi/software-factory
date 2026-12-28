import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { Member } from "../../api/types";
import { SwitchOff } from "./SwitchOff";

// Only what the button reads. An app may have given a member more fields of its own.
const ASHA = {
  id: "7",
  email: "asha@example.com",
  name: "Asha Rao",
  role: "MEMBER",
  active: true,
} as Member;

function show() {
  const fetch = vi.fn(() => Promise.resolve(new Response(null, { status: 204 })));
  vi.stubGlobal("fetch", fetch);
  render(
    <QueryClientProvider client={new QueryClient()}>
      <SwitchOff member={ASHA} />
    </QueryClientProvider>,
  );
  return { fetch, user: userEvent.setup() };
}

describe("switching a person off", () => {
  it("asks first, and does nothing when cancelled", async () => {
    const { fetch, user } = show();
    await user.click(screen.getByRole("button", { name: "Switch off Asha Rao" }));
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    expect(fetch).not.toHaveBeenCalled();
  });

  it("switches off after a yes", async () => {
    const { fetch, user } = show();
    await user.click(screen.getByRole("button", { name: "Switch off Asha Rao" }));
    await user.click(screen.getByRole("button", { name: "Yes, switch off" }));
    await vi.waitFor(() => expect(fetch).toHaveBeenCalled());
  });
});
