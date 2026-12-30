import { render, screen } from "@testing-library/react";

import Markdown from "../components/Markdown";

const LONG_NAME = "a_recruiter_adds_a_position_with_all_its_values";

test("in a table the long texts get the room, and a name is never broken", () => {
  render(
    <Markdown text={`| Check | Test | Today |\n| --- | --- | --- |\n| REQ-10 | ${LONG_NAME} | It fails, because nobody can add one |`} />,
  );
  const column = (name: string) => screen.getByRole("columnheader", { name });
  expect(column("Check")).toHaveClass("@2xl:whitespace-nowrap");
  expect(column("Today")).not.toHaveClass("@2xl:whitespace-nowrap");
  // Otherwise this one word would take the room of the last column.
  expect(screen.getByRole("cell", { name: LONG_NAME })).toHaveClass("wrap-anywhere");
  expect(screen.getByText("REQ-10")).toHaveClass("whitespace-nowrap");
});

test("many short columns may break, or the table would be too wide", () => {
  const row = (word: string) => `| ${Array.from({ length: 5 }, (_, at) => `${word} number ${at}`).join(" | ")} |`;
  render(<Markdown text={`${row("Heading")}\n${"| --- ".repeat(5)}|\n${row("Text")}`} />);
  expect(screen.getByRole("cell", { name: "Text number 0" })).not.toHaveAttribute("class");
});
