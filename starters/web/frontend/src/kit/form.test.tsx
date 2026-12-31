import { act, fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";
import { FormPanel, type Field, type Values } from "./FormPanel";
import { Kit } from "./Kit";

const FIELDS: Field[] = [
  { name: "name", title: "Name" },
  { name: "note", title: "Note", type: "long", free: true },
];
const LOST = () => Promise.reject(new Error("We can't tell whether this was saved."));
/** What the server answers when the version isn't the newest one. */
const other = (current: unknown) => () =>
  Promise.reject(Object.assign(new Error("Somebody else changed this in the meantime."), { current }));

interface How {
  fields?: Field[];
  values?: Values;
  /** The answers to one try after the other. After them, everything is saved. */
  answers?: (() => Promise<unknown>)[];
  onMine?: (current: unknown) => void;
}

function show({ fields = FIELDS, values, answers = [], onMine }: How = {}) {
  const onSave = vi.fn((_: Values) => answers.shift()?.() ?? Promise.resolve());
  function Page() {
    const [end, setEnd] = useState("");
    return end ? (
      <p>{end}</p>
    ) : (
      <FormPanel
        title="Edit"
        save="Save"
        {...{ fields, values, onSave, onMine }}
        onDone={() => setEnd("It is saved")}
        onClose={() => setEnd("It is closed")}
      />
    );
  }
  render(<Page />, { wrapper: Kit });
  return { user: userEvent.setup(), onSave };
}

const field = (label: string) => screen.getByLabelText<HTMLInputElement>(label);
const button = (name: string) => screen.getByRole("button", { name });
const question = () => screen.queryByText("Leave without saving?");

describe("leaving a form", () => {
  it("asks, and 'Keep editing' leads back to where the person was typing", async () => {
    const { user, onSave } = show();
    await user.type(field("Name"), "Drill");
    const save = button("Save");
    await user.keyboard("{Escape}");
    // In a browser, a click on a button that turns into "Save" saves.
    expect(button("Keep editing")).not.toBe(save);
    expect(document.activeElement).toBe(button("Keep editing"));
    await user.keyboard("{Enter}");
    expect(question()).toBeNull();
    expect(document.activeElement).toBe(field("Name"));
    expect(onSave).not.toHaveBeenCalled();
    await user.click(button("Cancel"));
    await user.click(button("Leave"));
    screen.getByText("It is closed");
  });

  it.each([
    ["on the X", (user: ReturnType<typeof userEvent.setup>) => user.dblClick(button("Close"))],
    ["beside the form", (user: ReturnType<typeof userEvent.setup>) => user.dblClick(document.querySelector(".k-shade")!)],
    ["on Escape", (user: ReturnType<typeof userEvent.setup>) => user.keyboard("{Escape}{Escape}")],
  ])("keeps the text when somebody presses twice %s", async (_, twice) => {
    const { user } = show();
    await user.type(field("Name"), "Drill");
    await twice(user);
    expect(question()).toBeTruthy();
    expect(field("Name").value).toBe("Drill");
  });

  it("asks also at 'Back', and needs one step of the history for that, not one each time", async () => {
    const { user } = show();
    const steps = window.history.length;
    await user.type(field("Name"), "Ten minutes of typing");
    for (let time = 0; time < 2; time += 1) {
      act(() => window.history.back());
      await screen.findByText("Leave without saving?");
      await user.click(button("Keep editing"));
    }
    expect(field("Name").value).toBe("Ten minutes of typing");
    await user.clear(field("Name"));
    await user.type(field("Name"), "Again");
    expect(window.history.length).toBe(steps + 1);
  });

  it("needs no question when nothing was typed, also with a first field that is locked", async () => {
    const { user } = show({ fields: [{ name: "number", title: "Number", locked: "It never changes." }, ...FIELDS] });
    expect(document.activeElement).toBe(field("Name"));
    await user.keyboard("{Escape}");
    screen.getByText("It is closed");
  });
});

describe("saving a form", () => {
  it("says that a text is too long, and never cuts it", async () => {
    const { user, onSave } = show();
    const link = `https://example.com/${"a".repeat(230)}`;
    await user.click(field("Name"));
    await user.paste(link);
    await user.click(button("Save"));
    screen.getByText("Use at most 200 characters. These are 250.");
    expect(field("Name").value).toBe(link);
    expect(onSave).not.toHaveBeenCalled();
  });

  it("takes nothing any more while it saves, because that would be lost", async () => {
    let end = () => undefined as void;
    const { user } = show({ answers: [() => new Promise<void>((done) => (end = done))] });
    await user.type(field("Name"), "Drill{Enter}");
    await screen.findByRole("button", { name: "Saving…" });
    await user.type(field("Name"), "s");
    expect(field("Name").value).toBe("Drill");
    act(() => end());
    await screen.findByText("It is saved");
  });

  it("can be left with Escape after it failed", async () => {
    const { user } = show({ values: { name: "Drill" }, answers: [LOST] });
    const save = button("Save");
    await user.click(save);
    // A browser takes the keyboard from a button that is switched off.
    save.blur();
    await screen.findByText("We can't tell whether this was saved.");
    await user.keyboard("{Escape}");
    screen.getByText("It is closed");
  });

  it("isn't blamed on somebody else when only the answer got lost", async () => {
    const mine = { name: "Drill", note: null, version: 2 };
    const { user } = show({ answers: [LOST, other(mine)], onMine: () => undefined });
    await user.type(field("Name"), "Drill ");
    await user.click(button("Save"));
    await screen.findByText("We can't tell whether this was saved.");
    await user.click(button("Save"));
    await screen.findByText("It is saved");
  });

  it("shows what somebody else wrote, and an empty field stays empty", async () => {
    const seen: unknown[] = [];
    const theirs = { name: "Big drill", note: null, version: 2 };
    const { user, onSave } = show({
      values: { name: "Drill", note: "Blue" },
      answers: [other(theirs)],
      onMine: (current) => seen.push(current),
    });
    await user.type(field("Name"), "s{Enter}");
    await screen.findByText("Name: Big drill");
    screen.getByText("Note: empty");
    await user.click(button("Take the new version"));
    await user.click(button("Save"));
    await screen.findByText("It is saved");
    expect(seen).toEqual([theirs]);
    expect(onSave.mock.lastCall?.[0]).toEqual({ name: "Big drill", note: "" });
  });

  it("says that somebody else was faster also where the page has no answer to it", async () => {
    const { user } = show({ values: { name: "Drill" }, answers: [other({ name: "Big drill" })] });
    await user.type(field("Name"), "s{Enter}");
    await screen.findByText("Somebody else changed this in the meantime.");
  });

  it("leaves a number as it was typed when somebody scrolls on", async () => {
    const { user } = show({ fields: [{ name: "price", title: "Price", type: "number" }] });
    await user.type(field("Price"), "1200");
    // A browser changes the number only while the keyboard is in the field.
    fireEvent.wheel(field("Price"));
    expect(document.activeElement).not.toBe(field("Price"));
    expect(field("Price").value).toBe("1200");
  });
});
