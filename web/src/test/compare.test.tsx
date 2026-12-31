import { screen } from "@testing-library/react";

import { goTo, heading, openApp } from "./openApp";

const APPS = [
  { name: "Room Booking", about: "Rooms for a day", has_code: true },
  { name: "Shop", about: "Not connected yet", has_code: false },
];

beforeEach(() => sessionStorage.clear());

test("an app can be compared with what every product has, as a request to read and send", async () => {
  const app = openApp("#/products/Room%20Booking", { "/api/apps": APPS });
  await heading("Room Booking");
  await goTo(/Compare with the standard/);
  await heading("New request");
  expect(await screen.findByDisplayValue("Compare Room Booking with the standard")).toBeInTheDocument();
  expect(screen.getByDisplayValue(/as it is today with the list of what every product has/)).toBeInTheDocument();
  expect(screen.getByDisplayValue(/Don't add or change anything in the app/)).toBeInTheDocument();
  // A plan comes first: the report, and a module for each gap, to approve.
  expect(screen.getByRole("checkbox", { name: /plan it first/ })).toBeChecked();
  // Nothing was sent: the person reads the request and sends it.
  expect(app.sent()).toBeUndefined();
});

test("an app whose code the factory doesn't know can't be compared", async () => {
  openApp("#/products/Shop", { "/api/apps": APPS });
  await heading("Shop");
  expect(await screen.findByText("Who looks after it")).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: /Compare with the standard/ })).toBeNull();
});
