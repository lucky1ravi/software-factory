import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { HashRouter } from "react-router-dom";
import { expect, it, vi } from "vitest";
import type { Me } from "../../api/types";
import { Kit } from "../../kit/Kit";
import { HomePage } from "./HomePage";

const ME: Me = { name: "Priya Nair", email: "priya@example.com", role: "ADMIN", photo: null, version: 2 };
const TEAM = { rows: [], found: 3, total: 3, page: 1, size: 1, counts: { active: 12, off: 1 } };
const NEWS = {
  fresh: 1,
  rows: [{ id: 9, seen: false, link: "/team", kind: "team", title: "News 9", body: "", when: "2026-12-01T09:00:00Z" }],
};

it("shows its other parts when one fails", async () => {
  const server = (path: string) => {
    const fails = path === "/api/history/page?size=5&view=changes";
    const body = path.includes("/notifications/") ? NEWS : TEAM;
    return Promise.resolve(new Response(JSON.stringify(fails ? {} : body), { status: fails ? 500 : 200 }));
  };
  vi.stubGlobal("fetch", vi.fn(server));
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <Kit>
        <HashRouter>
          <HomePage me={ME} />
        </HashRouter>
      </Kit>
    </QueryClientProvider>,
  );
  expect(await screen.findByText("That didn't work. Try again.")).toBeTruthy();
  expect(await screen.findByText("12")).toBeTruthy();
  expect(await screen.findByText("News 9")).toBeTruthy();
});
