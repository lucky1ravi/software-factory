import { act, render, renderHook, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { Frame } from "./Frame";
import { useKept } from "./kept";
import { Kit, useKit } from "./Kit";
import { Menu } from "./Menu";
import { Badge, Head } from "./parts";
import { cut, ListTable, type ListColumn } from "./ListTable";
import { usePlace } from "./place";

interface Task {
  id: number;
  title: string;
  done: boolean;
  who: string;
}
const TASKS: Task[] = Array.from({ length: 3000 }, (_, n) => ({
  id: n + 1,
  title: `Task ${n + 1}`,
  done: n % 3 === 0,
  who: n % 2 ? "Asha" : "Émile",
}));
const COLUMNS: ListColumn<Task>[] = [
  { title: "Task", show: (t) => t.title, by: (t) => t.title },
  { title: "Who", show: (t) => t.who, by: (t) => t.who },
];
const HOW = {
  rows: TASKS,
  columns: COLUMNS,
  words: (t: Task) => `${t.title} ${t.who}`,
  views: [
    { title: "Open", value: "open", fits: (t: Task) => !t.done },
    { title: "Done", value: "done", fits: (t: Task) => t.done },
  ],
  filters: [{ title: "Who", name: "who", options: [["Asha", "Asha"]] as [string, string][], of: (t: Task) => t.who }],
};
const CHOSEN = { search: "", view: "open", filters: {}, sort: "Task", down: false, page: 1, size: 25 };

beforeEach(() => {
  localStorage.clear();
  vi.restoreAllMocks();
});

describe("a list in the browser", () => {
  it("sorts numbers in a text as numbers, and cuts it into pages", () => {
    const part = cut(HOW, CHOSEN);
    expect(part.rows.slice(0, 2).map((t) => t.title)).toEqual(["Task 2", "Task 3"]);
    expect(part).toMatchObject({ found: 2000, total: 3000, counts: { open: 2000, done: 1000 } });
    expect(cut(HOW, { ...CHOSEN, down: true }).rows[0]?.title).toBe("Task 3000");
  });

  it("shows the last page when the wanted one is gone, and changes nothing in the list itself", () => {
    const before = [...TASKS];
    expect(cut(HOW, { ...CHOSEN, page: 999 }).page).toBe(80);
    expect(TASKS).toEqual(before);
  });

  it("finds the words in any order, together with view and filter", async () => {
    expect(cut(HOW, { ...CHOSEN, search: "asha  TASK 12" }).rows.map((t) => t.title)).toContain("Task 12");
    render(
      <Kit>
        <ListTable {...HOW} label="Tasks" find="Search tasks" sort={{ by: "Task" }} name={(t) => t.title} empty={{ title: "None" }} />
      </Kit>,
    );
    const user = userEvent.setup();
    await user.type(screen.getByRole("searchbox"), "nothing like this");
    await user.click(await screen.findByRole("button", { name: "Clear search and filters" }));
    await user.click(screen.getByRole("button", { name: "Page 2" }));
    expect(screen.getByText("26–50")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: /Done/ }));
    expect(screen.getByText("1–25")).toBeTruthy();
  });
});

it("comes back from one entry to the same list, and from the menu to a fresh one", async () => {
  function Page() {
    const place = usePlace();
    return place === "/" ? (
      <ListTable {...HOW} label="Tasks" find="Search tasks" sort={{ by: "Task" }} name={(t) => t.title} empty={{ title: "None" }} />
    ) : (
      <a href="#/">Tasks</a>
    );
  }
  window.location.hash = "#/";
  const page = render(<Page />, { wrapper: Kit });
  const user = userEvent.setup();
  await user.click(screen.getByRole("button", { name: /Done/ }));
  await user.type(screen.getByRole("searchbox"), "asha");
  await screen.findByRole("button", { name: "Clear all" });
  await user.click(screen.getByRole("button", { name: "Page 2" }));
  act(() => void (window.location.hash = "#/tasks/8"));
  await screen.findByRole("link", { name: "Tasks" });
  act(() => window.history.back());
  const field = await screen.findByRole<HTMLInputElement>("searchbox");
  expect(field.value).toBe("asha");
  screen.getByText("26–50");
  screen.getByRole("button", { name: /Done/, pressed: true });
  // Also after a reload.
  page.unmount();
  render(<Page />, { wrapper: Kit });
  screen.getByText("26–50");
  act(() => void (window.location.hash = "#/tasks/8"));
  await user.click(await screen.findByRole("link", { name: "Tasks" }));
  await waitFor(() => expect(screen.getByRole<HTMLInputElement>("searchbox").value).toBe(""));
  screen.getByText("1–25");
});

describe("what stays in the browser", () => {
  const isList = (found: unknown): found is string[] =>
    Array.isArray(found) && found.every((one) => typeof one === "string");
  const kept = () => renderHook(() => useKept<string[]>("tasks", [], isList));

  it("is there again after the page was closed", () => {
    const { result, unmount } = kept();
    act(() => result.current.change((now) => [...now, "Milk"]));
    unmount();
    expect(kept().result.current.value).toEqual(["Milk"]);
  });

  it("keeps what another open tab added meanwhile", () => {
    const { result } = kept();
    localStorage.setItem("tasks", '["From the other tab"]');
    act(() => result.current.change((now) => [...now, "Mine"]));
    expect(result.current.value).toEqual(["From the other tab", "Mine"]);
  });

  it("is the same everywhere on the page, also when 'Undo' comes after its page was closed", () => {
    const closed = kept();
    closed.unmount();
    const here = kept();
    const there = kept();
    act(() => closed.result.current.change((now) => [...now, "Milk"]));
    expect([here.result.current.value, there.result.current.value]).toEqual([["Milk"], ["Milk"]]);
  });

  it("follows a change in another tab", () => {
    const { result } = kept();
    localStorage.setItem("tasks", '["Other"]');
    act(() => void window.dispatchEvent(new StorageEvent("storage", { key: "tasks" })));
    expect(result.current.value).toEqual(["Other"]);
  });

  it("says when what was saved is broken, and doesn't throw it away", () => {
    localStorage.setItem("tasks", '["Mi');
    const { result } = kept();
    expect(result.current.value).toEqual([]);
    expect(result.current.problem).toContain("can't be read");
    act(() => result.current.change(() => ["New"]));
    expect(localStorage.getItem("tasks-unreadable")).toBe('["Mi');
  });

  const refuse = (name: string) =>
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new DOMException("no", name);
    });

  it("changes nothing when the browser is full, and never says that it's saved", async () => {
    refuse("QuotaExceededError");
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    function Page() {
      const { value, change } = useKept<string[]>("tasks", [], isList);
      const { tell } = useKit();
      const act = () => {
        change((now) => [...now, "Too much"]);
        tell("Saved");
      };
      return (
        <Menu label="More" items={[{ title: "Add", act }]}>
          {value.length} tasks
        </Menu>
      );
    }
    render(<Page />, { wrapper: Kit });
    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: "More" }));
    await user.click(screen.getByRole("menuitem", { name: "Add" }));
    expect((await screen.findByRole("alert")).textContent).toContain("wasn't saved");
    expect(screen.queryByText("Saved")).toBeNull();
    expect(screen.getByText("0 tasks")).toBeTruthy();
  });

  it("works without saving where the browser forbids it, and says so", () => {
    refuse("SecurityError");
    const { result } = kept();
    act(() => result.current.change(() => ["One"]));
    act(() => result.current.change((now) => [...now, "Two"]));
    expect(result.current.value).toEqual(["One", "Two"]);
    expect(result.current.problem).toContain("gone when you close it");
    // Another page has them too, until everything is closed.
    expect(kept().result.current.value).toEqual(["One", "Two"]);
  });
});

it("shows a menu only when there is more than one page", () => {
  const places = [
    { to: "/", title: "Tasks", icon: "list" },
    { to: "/archive", title: "Archive", icon: "archive" },
  ] as const;
  const frame = (some: number) => (
    <Frame product="Lists" places={places.slice(0, some)} now="/archive">
      Text
    </Frame>
  );
  const { rerender } = render(frame(1));
  expect(screen.queryByRole("navigation")).toBeNull();
  rerender(frame(2));
  expect(screen.getByRole("link", { name: "Archive" }).getAttribute("aria-current")).toBe("page");
  expect(screen.getByRole("link", { name: "Tasks" }).getAttribute("aria-current")).toBeNull();
});

it("keeps the menu item marked on the pages under it", () => {
  const places = [
    { to: "/", title: "Tasks", icon: "list", under: "/tasks" },
    { to: "/archive", title: "Archive", icon: "archive" },
  ] as const;
  render(
    <Frame product="Lists" places={[...places]} now="/tasks/7">
      Text
    </Frame>,
  );
  expect(screen.getByRole("link", { name: "Tasks" }).getAttribute("aria-current")).toBe("page");
});

it("shows the way back above the title, and the state beside it", () => {
  render(<Head title="Milk" path={[["Tasks", "#/"]]} after={<Badge tone="bad">Late</Badge>} />);
  expect(screen.getByRole("link", { name: "Tasks" }).getAttribute("href")).toBe("#/");
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Milk Late");
});
