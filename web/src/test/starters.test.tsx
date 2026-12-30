import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import type { Starter } from "../api/types";
import { goTo, heading, openApp } from "./openApp";

const WEB: Starter = {
  id: "web", title: "Web app with sign-in", picture: "screen", in_short: "For products that keep data.", cost: "About US$71 a month",
  runs: "On AWS", good_for: ["Several people"], not_for: ["A calculator"],
  stack: [
    { part: "Server", tool: "Java", does: "The language", version: "21" },
    { part: "Data", tool: "PostgreSQL", does: "Keeps the data", version: "16" },
  ],
  ready: [{ title: "Team", text: "Add people" }], missing: ["No payments"], start: "docker compose up", folder: "starters/web",
  by_hand: false, products: ["Room Booking"],
};
const AGENT: Starter = { ...WEB, id: "agent", title: "AI agent", in_short: "For a small helper.", by_hand: true, products: null };
const ANSWERS = { "/api/starters": [WEB, AGENT] };

beforeEach(() => sessionStorage.clear());

test("one starter at a time, with its tools and versions", async () => {
  openApp("#/starters", ANSWERS);
  await heading("Starters");
  const java = await screen.findByRole("row", { name: /Java/ });
  expect(within(java).getByText("21")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Room Booking" })).toHaveAttribute("href", "#/products/Room%20Booking");
  await goTo("AI agent");
  expect(await screen.findByText("For a small helper.")).toBeInTheDocument();
  expect(screen.queryByText("For products that keep data.")).toBeNull();
  // A developer starts this one, and nobody counts its products.
  expect(screen.queryByRole("link", { name: "Start a product with it" })).toBeNull();
  expect(screen.queryByText("Products made with it")).toBeNull();
});

test("a new request starts with the picked kind, and what was typed stays", async () => {
  sessionStorage.setItem("new-request", JSON.stringify({ title: "Holiday list" }));
  openApp("#/starters/web", ANSWERS);
  await goTo("Start a product with it");
  await heading("New request");
  expect(await screen.findByRole("radio", { name: /Web app with sign-in/ })).toBeChecked();
  expect(screen.getByDisplayValue("Holiday list")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("radio", { name: /One web page/ }));
  expect(screen.getByRole("radio", { name: /One web page/ })).toBeChecked();
});

test("an unknown address shows the first starter", async () => {
  openApp("#/starters/nothing", ANSWERS);
  expect(await screen.findByText("For products that keep data.")).toBeInTheDocument();
});
