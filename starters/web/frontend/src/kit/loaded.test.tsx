import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import { ApiError } from "../api/client";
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
