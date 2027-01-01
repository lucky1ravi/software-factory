import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { Confirm } from "./Confirm";
import { Chart, Meter, Split, Stat, steps } from "./figures";
import { Finder, type Found } from "./Finder";
import { Frame, type Place } from "./Frame";
import { Kit, Over } from "./Kit";
import { Menu } from "./Menu";
import { Facts, Icon, Person, Todo, Waiting } from "./parts";
import { Offer, Pick, Row, Rows, Sections, Tabs, Toggle } from "./sections";
import { Site } from "./Site";
import { TableView } from "./TableView";
import { ago } from "./time";

const MONTHS = ["Oct", "Nov", "Dec"];
const SALES = { title: "Sales", labels: MONTHS, series: [{ title: "This year", values: [1200, 0, 3400] }] };
const TWO = [...SALES.series, { title: "Last year", values: [900, 1100, 1300] }];
const told = () => screen.getByRole("status").textContent;
const texts = (all: HTMLElement[]) => all.map((one) => one.textContent);

describe("Escape", () => {
  const nothing = () => undefined;

  it("closes a panel whose button is gone after the click", async () => {
    function Bell() {
      const [seen, setSeen] = useState(false);
      const body = () => (seen ? <p>You have seen everything.</p> : <button onClick={() => setSeen(true)}>Seen</button>);
      return (
        <Menu label="News" items={[]} body={body}>
          News
        </Menu>
      );
    }
    render(<Bell />, { wrapper: Kit });
    const user = userEvent.setup();
    await user.tab();
    await user.keyboard("{Enter}{Enter}");
    screen.getByText("You have seen everything.");
    await user.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(document.activeElement).toBe(screen.getByRole("button", { name: "News" }));
  });

  it("closes a question that failed, and only what is on top", async () => {
    const onClose = vi.fn();
    render(
      <Kit>
        <Confirm title="Delete it?" says={[]} act="Delete" onAct={() => Promise.reject(new Error("No."))} onDone={nothing} onClose={onClose} />
        <Menu label="More" items={[{ title: "Print", act: nothing }]}>
          More
        </Menu>
      </Kit>,
    );
    const user = userEvent.setup();
    const act = screen.getByRole("button", { name: "Delete" });
    await user.click(act);
    act.blur();
    await screen.findByText("No.");
    fireEvent.click(screen.getByRole("button", { name: "More" }));
    await user.keyboard("{Escape}");
    expect(screen.queryByRole("menu")).toBeNull();
    expect(onClose).not.toHaveBeenCalled();
    await user.keyboard("{Escape}");
    expect(onClose).toHaveBeenCalledOnce();
  });
});

describe("the keyboard", () => {
  it("goes back only when the page can be used again", async () => {
    render(<Finder find={() => []} />, { wrapper: Kit });
    const button = screen.getByRole("button", { name: /Search/ });
    await userEvent.click(button);
    const usable: boolean[] = [];
    button.addEventListener("focus", () => usable.push(!button.closest("[inert]")));
    // As in Safari, where a timer can be quicker than the drawing of the page.
    vi.stubGlobal("setTimeout", (work: () => void) => (work(), 0));
    fireEvent.keyDown(document.body, { key: "Escape" });
    expect(usable).toEqual([true]);
  });

  it("goes back to the button after one question follows another", async () => {
    function Page() {
      const [at, setAt] = useState(0);
      const ask = (title: string, next: number) => (
        <Confirm key={title} title={title} says={[]} act="Yes" onAct={() => Promise.resolve()} onDone={() => setAt(next)} onClose={() => setAt(0)} />
      );
      return (
        <>
          <button onClick={() => setAt(1)}>Delete</button>
          {at === 1 && ask("Delete it?", 2)}
          {at === 2 && ask("Its files too?", 0)}
        </>
      );
    }
    render(<Page />, { wrapper: Kit });
    const user = userEvent.setup();
    const button = screen.getByRole("button", { name: "Delete" });
    await user.click(button);
    await user.click(screen.getByRole("button", { name: "Yes" }));
    await screen.findByRole("dialog", { name: "Its files too?" });
    await user.keyboard("{Escape}");
    expect(document.activeElement).toBe(button);
  });

  it("goes back to the page when two boxes close together", async () => {
    function Page() {
      const [open, setOpen] = useState(false);
      const [asked, setAsked] = useState(false);
      const close = () => {
        setAsked(false);
        setOpen(false);
      };
      return (
        <>
          <button onClick={() => setOpen(true)}>Files</button>
          {open && (
            <Over title="All files" onClose={close} foot={<button onClick={() => setAsked(true)}>Remove all</button>}>
              {asked && <Confirm title="Remove them?" says={[]} act="Yes" onAct={() => Promise.resolve()} onDone={close} onClose={() => setAsked(false)} />}
            </Over>
          )}
        </>
      );
    }
    render(<Page />, { wrapper: Kit });
    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: "Files" }));
    await user.click(screen.getByRole("button", { name: "Remove all" }));
    await user.keyboard("{Escape}");
    expect(document.activeElement).toBe(screen.getByRole("button", { name: "Remove all" }));
    await user.click(screen.getByRole("button", { name: "Remove all" }));
    await user.click(screen.getByRole("button", { name: "Yes" }));
    await waitFor(() => expect(document.activeElement).toBe(screen.getByRole("button", { name: "Files" })));
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});

describe("a person", () => {
  it("keeps the letters and their colour, whatever they did", () => {
    const { container } = render(
      <>
        <Person name="Asha" line="Member" />
        <Person name="Asha" did="added a user" line="ben@example.com" />
      </>,
    );
    const faces = [...container.querySelectorAll<HTMLElement>(".k-face")];
    expect(faces.map((face) => face.textContent)).toEqual(["A", "A"]);
    expect(new Set(faces.map((face) => face.style.background)).size).toBe(1);
    expect(container.textContent).toContain("Asha added a user");
  });
});

describe("what takes long", () => {
  it("says so after ten seconds", () => {
    vi.useFakeTimers();
    render(<Waiting />);
    expect(told()).toBe("Loading…");
    act(() => void vi.advanceTimersByTime(10_000));
    expect(told()).toBe("Loading… This takes longer than usual.");
    vi.useRealTimers();
  });
});

describe("a day", () => {
  it("is counted by the calendar", () => {
    const at = (day: number, hour: number) => new Date(2026, 11, day, hour);
    const said = (day: number, hour: number) => ago(at(day, hour).toISOString(), at(30, 10).getTime());
    expect(said(29, 9)).toBe("yesterday");
    // 35 hours ago, but not yesterday.
    expect(said(28, 23)).toBe("2 days ago");
    expect(said(29, 23)).toBe("11 hours ago");
  });
});

describe("a chart", () => {
  it("counts in round steps, and never in halves of a thing", () => {
    expect(steps(0, 3400)).toEqual([0, 1000, 2000, 3000, 4000]);
    expect(steps(0, 3)).toEqual([0, 1, 2, 3]);
    expect(steps(0, 0)).toEqual([0, 1]);
    expect(steps(-30, 100)).toEqual([-50, 0, 50, 100]);
    expect(steps(-9, -2)).toEqual([-10, -5, 0]);
  });

  it("has room in its head for a switch, before the button that shows the table", () => {
    render(<Chart {...SALES} acts={<button>12 weeks</button>} />);
    const names = within(screen.getByRole("region", { name: "Sales" })).getAllByRole("button").map((button) => button.getAttribute("aria-label") ?? button.textContent);
    expect(names).toEqual(["12 weeks", "Show as a table: Sales"]);
  });

  it("says its last value, and the others to the arrow keys", async () => {
    render(<Chart {...SALES} show={(value) => `₹${value}`} />);
    const drawing = screen.getByRole("img", { name: "Sales. Dec: This year ₹3400" });
    const user = userEvent.setup();
    await user.tab();
    await user.tab();
    expect(document.activeElement).toBe(drawing);
    expect(told()).toBe("Dec₹3400 ");
    await user.keyboard("{ArrowLeft}");
    expect(told()).toContain("Nov₹0");
    await user.keyboard("{Home}{ArrowLeft}");
    expect(told()).toContain("Oct₹1200");
    await user.tab();
    expect(told()).toBe("");
  });

  it("shows the value under the mouse", () => {
    render(<Chart {...SALES} series={TWO} />);
    const drawing = screen.getByRole("img");
    fireEvent.pointerMove(drawing, { clientX: 10, pointerType: "mouse" });
    expect(told()).toBe("Oct1,200 This year900 Last year");
    fireEvent.pointerMove(drawing, { clientX: 5000, pointerType: "mouse" });
    expect(told()).toContain("Dec3,400");
    fireEvent.pointerLeave(drawing, { pointerType: "mouse" });
    expect(told()).toBe("");
  });

  it("shows the same numbers as a table", async () => {
    render(<Chart {...SALES} series={TWO} along="Month" />);
    const button = screen.getByRole("button", { name: "Show as a table: Sales" });
    await userEvent.click(button);
    expect(button.getAttribute("aria-pressed")).toBe("true");
    expect(texts(screen.getAllByRole("columnheader"))).toEqual(["Month", "This year", "Last year"]);
    expect(texts(within(screen.getByRole("row", { name: /^Dec/ })).getAllByRole("cell"))).toEqual(["3,400", "1,300"]);
  });

  it("says that there is nothing, instead of an empty drawing", () => {
    render(<Chart {...SALES} series={[{ title: "This year", values: [0, 0, 0] }]} none="No sales yet" />);
    screen.getByText("No sales yet");
    expect(screen.queryByRole("button")).toBeNull();
    expect(screen.queryByRole("img")).toBeNull();
  });

  it.each([
    ["bars", [5, -3, 0]],
    ["bars", [-5, -3, -1]],
    ["line", [-5, 12.5, 0]],
    ["line", [7]],
  ] as const)("draws %s with the values %j without a gap in the numbers", (kind, values) => {
    // The same name twice, such as "Mon" in two weeks, is no problem.
    const warned = vi.spyOn(console, "error");
    const labels = values.map(() => "Mon");
    const { container } = render(<Chart title="A" kind={kind} labels={labels} series={[{ title: "B", values: [...values] }]} last />);
    expect(container.innerHTML).not.toMatch(/NaN|Infinity|undefined/);
    expect(warned).not.toHaveBeenCalled();
  });
});

describe("a key figure", () => {
  it("says which way it went, and whether that is good", () => {
    const { container, rerender } = render(<Stat title="Orders" value={1234} change={12} text="since last month" />);
    const change = () => [container.querySelector("em")?.className, container.querySelector("em")?.textContent];
    screen.getByText("1,234");
    expect(change()).toEqual(["good", "+12"]);
    rerender(<Stat title="Complaints" value={3} change={2} good="less" show={(n) => `${n}%`} />);
    expect(change()).toEqual(["bad", "+2%"]);
    rerender(<Stat title="Orders" value={1234} change={-3} trend={[4, 4, 4]} />);
    expect(change()).toEqual(["bad", "−3"]);
    expect(container.innerHTML).not.toContain("NaN");
    rerender(<Stat title="Orders" value={1234} change={0} />);
    expect(change()).toEqual(["", "±0"]);
  });

  it("waits for its number without a wrong one", () => {
    render(<Stat title="Orders" />);
    screen.getByText("…");
  });

  it("warns when nearly all is used, and copes with nothing at all", () => {
    const { container } = render(
      <>
        <Meter title="Seats" value={8} of={10} />
        <Meter title="Space" value={3} of={0} text="3 GB" />
        <Split parts={[{ title: "Paid", value: 3 }, { title: "Open", value: 1 }]} />
        <Split parts={[{ title: "None", value: 0 }]} />
      </>,
    );
    expect(screen.getByText("8 of 10").closest(".k-meter")?.className).toContain("warn");
    expect(screen.getByText("3 GB").closest(".k-meter")?.className).not.toContain("warn");
    screen.getByText("75%");
    screen.getByText("0%");
    expect(container.innerHTML).not.toContain("NaN");
  });
});

describe("a list with very long words", () => {
  it("lets only those break, and keeps ordinary words whole", () => {
    const long = "Longnumber".repeat(10);
    const rows = [{ id: 1, name: "Phone", note: long }];
    render(
      <TableView
        label="Things"
        find="Search things"
        columns={[
          { title: "Name", show: (row) => row.name },
          { title: "Number", show: (row) => <b>{row.note}</b> },
        ]}
        name={(row) => row.name}
        empty={{ title: "None" }}
        chosen={{ search: "", filters: {}, sort: "", down: false, page: 1, size: 25 }}
        choose={() => undefined}
        data={{ rows, found: 1, total: 1, page: 1, size: 25, counts: {} }}
      />,
    );
    const breaks = (text: string) => screen.getByText(text).closest("td")?.hasAttribute("data-long");
    expect([breaks("Phone"), breaks(long)]).toEqual([false, true]);
  });
});

describe("the parts of a page", () => {
  it("are links, and mark where the person is", () => {
    const items = [
      { id: "a", title: "Details", to: "#/things/7", icon: "info" as const },
      { id: "b", title: "History", to: "#/things/7/history", icon: "clock" as const, count: 1200 },
    ];
    render(
      <>
        <Tabs items={items} now="b" />
        <Sections items={items} now="a">
          All about it
        </Sections>
      </>,
    );
    const all = screen.getAllByRole("link").map((one) => [
      one.textContent,
      one.getAttribute("href"),
      one.getAttribute("aria-current"),
    ]);
    expect(all).toEqual([
      ["Details", "#/things/7", null],
      ["History1,200", "#/things/7/history", "page"],
      ["Details", "#/things/7", "page"],
      ["History", "#/things/7/history", null],
    ]);
  });

  it("show facts, what is due and an offer", () => {
    render(
      <>
        <Facts rows={[["Note", "One\nTwo"], ["Kind", <b key="kind">Laptop</b>]]} />
        <Todo rows={[{ id: 1, icon: "warning", tone: "bad", title: "Overdue", text: "Since Monday", acts: <button>Open</button> }]} />
        <Offer title="Team" price="₹499" per="a month" best facts={[["People", "10"]]} gets={["Charts"]}>
          <button>Choose Team</button>
        </Offer>
      </>,
    );
    expect(screen.getByText(/One\s+Two/).style.whiteSpace).toBe("pre-line");
    within(screen.getByText("Overdue").closest("li")!).getByRole("button", { name: "Open" });
    const offer = within(screen.getByRole("region", { name: "Team" }));
    offer.getByText("Recommended");
    offer.getByRole("button", { name: "Choose Team" });
  });

  it("lets one of a few be picked", async () => {
    const onChange = vi.fn();
    render(<Pick label="Time" options={[["30", "30 days"], ["365", "A year"]]} value="30" onChange={onChange} />);
    screen.getByRole("button", { name: "30 days", pressed: true });
    await userEvent.click(screen.getByRole("button", { name: "A year" }));
    expect(onChange).toHaveBeenCalledWith("365");
  });
});

describe("a switch", () => {
  function Emails({ save }: { save: (on: boolean) => Promise<unknown> }) {
    const [on, setOn] = useState(false);
    const change = async (next: boolean) => {
      await save(next);
      setOn(next);
    };
    return (
      <Kit>
        <Rows>
          <Row icon="mail" title="Emails" text="Once a day">
            <Toggle on={on} label="Emails" onChange={change} />
          </Row>
        </Rows>
      </Kit>
    );
  }

  it("shows the change at once, and saves it only once", async () => {
    let done = () => {};
    const save = vi.fn(() => new Promise<void>((end) => (done = end)));
    render(<Emails save={save} />);
    const button = screen.getByRole("switch", { name: "Emails", checked: false });
    await userEvent.click(button);
    expect(button.getAttribute("aria-checked")).toBe("true");
    await userEvent.click(button);
    expect(save).toHaveBeenCalledExactlyOnceWith(true);
    done();
    await waitFor(() => expect(button.getAttribute("aria-disabled")).toBe("false"));
    expect(button.getAttribute("aria-checked")).toBe("true");
    expect(document.activeElement).toBe(button);
  });

  it("goes back when it couldn't be saved, and says so", async () => {
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    render(<Emails save={() => Promise.reject(new Error("The app can't be reached."))} />);
    await userEvent.click(screen.getByRole("switch"));
    expect((await screen.findByRole("alert")).textContent).toContain("The app can't be reached.");
    screen.getByRole("switch", { checked: false });
  });
});

describe("the search over everything", () => {
  const LAPTOP: Found = { title: "Laptop 7", text: "Asha Rao has it", to: "#/things/7" };
  const show = (find: (text: string) => Found[] | Promise<Found[]>, more = <></>) => {
    render(
      <Kit>
        <Finder asks="Search equipment" find={find} />
        {more}
      </Kit>,
    );
    return userEvent.setup();
  };

  it("opens with Ctrl K, and Enter goes to the first that fits", async () => {
    window.location.hash = "";
    const find = vi.fn(() => [LAPTOP, { title: "Laptop 8", to: "#/things/8" }]);
    const user = show(find);
    await user.keyboard("{Control>}k{/Control}");
    const field = screen.getByRole("searchbox", { name: "Search equipment" });
    expect(document.activeElement).toBe(field);
    await user.type(field, " lap ");
    expect((await screen.findByRole("link", { name: /Laptop 7/ })).textContent).toContain("Asha Rao has it");
    expect(find).toHaveBeenCalledExactlyOnceWith("lap");
    await user.keyboard("{ArrowDown}{ArrowDown}");
    expect(document.activeElement).toBe(screen.getByRole("link", { name: "Laptop 8" }));
    await user.keyboard("{ArrowUp}{ArrowUp}{Enter}");
    expect(window.location.hash).toBe("#/things/7");
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("gives the keyboard back when it's closed", async () => {
    const user = show(() => []);
    const button = screen.getByRole("button", { name: /Search equipment/ });
    await user.click(button);
    await user.type(screen.getByRole("searchbox"), "zebra");
    await screen.findByText("Nothing found for “zebra”.");
    await user.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(document.activeElement).toBe(button);
  });

  it("leaves out an answer that comes too late", async () => {
    let late: ((found: Found[]) => void) | undefined;
    const find = (text: string) => (text === "a" ? new Promise<Found[]>((end) => (late = end)) : [LAPTOP]);
    const user = show(find);
    await user.click(screen.getByRole("button"));
    await user.type(screen.getByRole("searchbox"), "a");
    await waitFor(() => expect(late).toBeDefined());
    await user.type(screen.getByRole("searchbox"), "b");
    await screen.findByRole("link", { name: /Laptop 7/ });
    late?.([{ title: "An old answer", to: "#/old" }]);
    await new Promise((end) => setTimeout(end, 20));
    expect(screen.queryByText("An old answer")).toBeNull();
  });

  it("says when it can't search, and tries again", async () => {
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    let works = false;
    const user = show(() => (works ? [LAPTOP] : Promise.reject(new Error("The app can't be reached."))));
    await user.click(screen.getByRole("button"));
    await user.type(screen.getByRole("searchbox"), "lap");
    await screen.findByText("The app can't be reached.");
    works = true;
    await user.click(screen.getByRole("button", { name: "Try again" }));
    await screen.findByRole("link", { name: /Laptop 7/ });
  });

  it("doesn't open over a question or a form", async () => {
    const nothing = () => undefined;
    const question = <Confirm title="Delete it?" says={[]} act="Delete" onAct={() => Promise.resolve()} onDone={nothing} onClose={nothing} />;
    const user = show(() => [], question);
    await user.keyboard("{Control>}k{/Control}");
    expect(screen.queryByRole("searchbox")).toBeNull();
  });
});

describe("the menu", () => {
  const PLACES: Place[] = [
    { to: "/", title: "Today", icon: "home" },
    { to: "/tasks", title: "Tasks", icon: "list", group: "Work", count: 1200, hot: true },
    { to: "/rooms", title: "Rooms", icon: "layers", group: "Work", count: 0 },
    { to: "/people", title: "People", icon: "people", group: "Company" },
    { to: "/money", title: "Money", icon: "coin", group: "Company" },
    { to: "/history", title: "History", icon: "clock", group: "Company" },
  ];
  const onA = (phone: boolean) =>
    vi.stubGlobal("matchMedia", () => ({ matches: phone, addEventListener: vi.fn(), removeEventListener: vi.fn() }));
  const show = (places = PLACES, now = "/tasks/7") =>
    render(
      <Kit>
        <Frame product="Stockroom" line="Acme" places={places} now={now} foot="Plan: Team">
          Text
        </Frame>
      </Kit>,
    );
  const bar = () => texts(within(screen.getByRole("navigation", { name: "Main menu" })).getAllByRole("link"));
  beforeEach(() => localStorage.clear());

  it("has its pages in groups, with how many wait there", () => {
    onA(false);
    show();
    const menu = within(screen.getByRole("navigation", { name: "Main menu" }));
    expect(texts(menu.getAllByRole("heading"))).toEqual(["Work", "Company"]);
    expect(texts(menu.getAllByRole("link"))).toEqual(["Today", "Tasks1,200", "Rooms", "People", "Money", "History"]);
    expect(menu.getByRole("link", { name: /Tasks/ }).getAttribute("aria-current")).toBe("page");
    menu.getByText("Acme");
    menu.getByText("Plan: Team");
    expect(screen.queryByRole("button", { name: "All pages" })).toBeNull();
  });

  it("has only the main pages at the bottom of a phone, and all behind a button", async () => {
    onA(true);
    show(PLACES.map((place) => ({ ...place, phone: ["/", "/tasks", "/money"].includes(place.to) })));
    expect(bar()).toEqual(["Today", "Tasks", "Money"]);
    const user = userEvent.setup();
    const button = screen.getByRole("button", { name: "All pages" });
    await user.click(button);
    const all = () => screen.queryByRole("navigation", { name: "All pages" });
    expect(within(all()!).getAllByRole("link")).toHaveLength(6);
    expect(document.activeElement?.textContent).toContain("Tasks");
    await user.keyboard("{Escape}");
    expect(all()).toBeNull();
    expect(document.activeElement).toBe(button);
    await user.click(button);
    await user.click(within(all()!).getByRole("link", { name: "History" }));
    expect(all()).toBeNull();
  });

  it("puts the first five at the bottom when nobody chose, and needs no button for five", () => {
    onA(true);
    show().unmount();
    show();
    expect(bar()).toEqual(["Today", "Tasks", "Rooms", "People", "Money"]);
    screen.getByRole("button", { name: "All pages" }).remove();
    show(PLACES.slice(0, 5));
    expect(screen.queryByRole("button", { name: "All pages" })).toBeNull();
  });

  it("isn't there for whoever has one page, who still sees the product's name", () => {
    onA(false);
    localStorage.setItem("menu-folded", "yes");
    show(PLACES.slice(0, 1), "/");
    expect(screen.queryByRole("navigation")).toBeNull();
    screen.getByText("Stockroom");
    // Somebody else on this computer folded their menu, which hides the name in it.
    expect(document.querySelector(".slim")).toBeNull();
  });

  it("shows the product's sign, or the first letter of its name", () => {
    onA(false);
    const mark = () => document.querySelector(".k-mark");
    const { unmount } = render(
      <Kit>
        <Frame product="Stockroom" places={PLACES} now="/">
          Text
        </Frame>
      </Kit>,
    );
    expect(mark()?.textContent).toBe("S");
    unmount();
    render(
      <Kit>
        <Frame product="Stockroom" sign={<Icon name="layers" />} places={PLACES} now="/">
          Text
        </Frame>
      </Kit>,
    );
    expect(mark()?.querySelector("svg")).toBeTruthy();
    expect(mark()?.textContent).toBe("");
  });

  it("is at the top of a website, and has a foot", () => {
    onA(false);
    render(
      <Kit>
        <Site product="Lakeside Flats" places={PLACES.slice(0, 3)} now="/rooms" top={<a href="#/in">Sign in</a>} foot="Lake Road 1">
          Text
        </Site>
      </Kit>,
    );
    expect(bar()).toEqual(["Today", "Tasks", "Rooms"]);
    expect(within(screen.getByRole("banner")).getByRole("link", { name: "Sign in" })).toBeTruthy();
    expect(screen.getByRole("contentinfo").textContent).toBe("Lake Road 1");
  });
});
