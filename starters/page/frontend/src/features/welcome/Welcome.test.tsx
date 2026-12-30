import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { App } from "../../App";

test("the page opens with a heading and the name of the product", () => {
  render(<App />);
  expect(screen.getByRole("heading", { level: 1 })).toBeDefined();
  expect(screen.getByText("Product")).toBeDefined();
});
