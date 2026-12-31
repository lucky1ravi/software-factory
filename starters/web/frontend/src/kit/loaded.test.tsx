import { QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HashRouter } from "react-router-dom";
import { expect, it, vi } from "vitest";
import { ApiError } from "../api/client";
import { newQueries } from "../api/queries";
import { DataTable } from "./DataTable";
import { Kit } from "./Kit";
import { Loaded, OnePage } from "./Loaded";
import { Head } from "./parts";

interface Thing {
  name: string;
}
const from = (data: Thing | undefined, error: Error | null = null) => ({ data, error, refetch: vi.fn() });
const show = (one: ReturnType<typeof from>) =>
  render(
    <OnePage kind="Item" above={["Equipment", "#/equipment"]} from={one}>
      {(thing) => <Head title={thing.name} />}
    </OnePage>,
  );
const title = () => screen.getByRole("heading", { level: 1 }).textContent;

it("keeps the title and the way back while one thing is loading, and shows it then", () => {
  const { unmount } = show(from(undefined));
  expect(title()).toBe("Item");
  screen.getByText("Loading…");
  expect(screen.getByRole("link", { name: "Equipment" }).getAttribute("href")).toBe("#/equipment");
  unmount();
  show(from({ name: "Laptop 7" }));
  expect(title()).toBe("Laptop 7");
});

it.each([400, 404])("says that the thing isn't there when the server answers %i", (status) => {
  show(from(undefined, new ApiError(status, "Not found")));
  screen.getByText("This item isn't there");
  screen.getByRole("link", { name: "Back to Equipment" });
  expect(screen.queryByRole("button", { name: "Try again" })).toBeNull();
});

it("says what went wrong with any other fault, and tries again", async () => {
  const one = from(undefined, new ApiError(500, "That didn't work. Try again."));
  show(one);
  expect(title()).toBe("Item");
  screen.getByText("That didn't work. Try again.");
  await userEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(one.refetch).toHaveBeenCalledOnce();
});

it("keeps what is there when loading it again fails, and says that it may be old", () => {
  show(from({ name: "Laptop 7" }, new ApiError(0, "The app can't be reached.")));
  expect(title()).toBe("Laptop 7");
  screen.getByText("This may be out of date.");
});

it("gives a part with a box of its own the same box while it's loading", () => {
  render(
    <Loaded from={from(undefined)} title="Repairs each month" wide={8}>
      {() => null}
    </Loaded>,
  );
  expect(screen.getByRole("region", { name: "Repairs each month" }).className).toContain("w8");
});

it("never shows the entries of one thing at another", async () => {
  const history = (id: number) => (
    <DataTable<{ id: string }>
      label="Who had it"
      queryKey="loans"
      path={`/api/equipment/${id}/history`}
      columns={[{ title: "Person", show: (row) => row.id }]}
      views={[{ title: "Late", value: "late" }]}
      find="Search"
      sort={{ by: "SINCE" }}
      name={(row) => row.id}
      empty={{ title: "Nobody" }}
    />
  );
  const seven = { rows: [{ id: "Asha had item 7" }], found: 1, total: 1, page: 1, size: 25, counts: { late: 1 } };
  const server = (path: string) =>
    Promise.resolve(path.includes("/7/") ? new Response(JSON.stringify(seven)) : new Response("", { status: 403 }));
  vi.stubGlobal("fetch", vi.fn(server));
  const queries = newQueries();
  const all = (id: number) => (
    <QueryClientProvider client={queries}>
      <Kit>
        <HashRouter>{history(id)}</HashRouter>
      </Kit>
    </QueryClientProvider>
  );
  const { rerender } = render(all(7));
  await screen.findByText("Asha had item 7");
  screen.getByRole("button", { name: "Late1" });
  rerender(all(8));
  await screen.findByText("This list can't be shown right now");
  expect(screen.queryByText("Asha had item 7")).toBeNull();
  // Nobody knows how many are late, so there is no "0" either.
  screen.getByRole("button", { name: "Late" });
});
