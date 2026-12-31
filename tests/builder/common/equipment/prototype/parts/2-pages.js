/* The pages of the admin, and the one for everybody. */
const views = [["All", () => true], ["Free", (i) => !i.holder], ["Given out", (i) => i.holder]].map(([title, of]) => ({ title, of }));
const columns = [{ title: "Number", value: (i) => i.number }, { title: "Name", value: (i) => i.name }, { title: "Kind", value: (i) => i.kind }];

function overviewPage(_, d) {
  const out = d.items.filter((i) => i.holder).length;
  const months = Array.from({ length: 12 }, (_x, n) => { const m = kit.day(0, 12); m.setDate(1); m.setMonth(m.getMonth() - 11 + n); return m; });
  const same = (a, b) => a.getMonth() === b.getMonth() && a.getFullYear() === b.getFullYear();
  const given = months.map((m) => d.items.flatMap((i) => i.loans).filter((l) => same(l.from, m)).length);
  return kit.head({ title: "Overview", text: "How much equipment there is, and how much of it is in use.", req: "REQ-6" })
    + kit.grid(
      kit.stat({ title: "All items", icon: "layers", value: d.items.length, size: "w4" }),
      kit.stat({ title: "Given out", icon: "people", value: out, text: `${Math.round((out / d.items.length) * 100)}% are in use`, size: "w4" }),
      kit.stat({ title: "Free", icon: "check", value: d.items.length - out, size: "w4" }),
      kit.chart({ id: "months", title: "Given out each month", text: "The last 12 months", labels: months.map((m) => m.toLocaleDateString("en-GB", { month: "short" })), along: "Month", kind: "bars", last: true, series: [{ title: "Items", values: given }] }),
    );
}

const equipmentPage = (_, d) => kit.head({ title: "Equipment", text: "Everything that the company owns, and who has it.", req: "REQ-2", acts: [{ title: "Add an item", icon: "plus", look: "main", open: "item" }] })
  + kit.table({
    id: "equipment", label: "Equipment", rows: d.items, views, find: "Search by number, name or person", search: ["number", "name", "holder"], sort: { by: "Number" }, name: (i) => i.number, to: (i) => `item/${i.id}`,
    filters: [{ title: "Kind", of: (i) => i.kind }], empty: { icon: "layers", title: "No equipment yet", text: "Add the first item." },
    columns: [...columns, { title: "Who has it", value: (i) => i.holder, show: holderOf }],
  });

const loansOf = (i) => kit.table({
  id: "loans", label: "Who had it", rows: i.loans.map((l, n) => ({ ...l, id: `l${n}` })), few: "An item is given out a few times a year", find: "Search by person", search: ["who"], sort: { by: "Since", down: true }, name: (l) => l.who,
  empty: { icon: "people", title: "Nobody had it yet", text: "Give it out, and the first person shows here." },
  columns: [{ title: "Person", value: (l) => l.who }, { title: "Since", value: (l) => l.from, show: (l) => kit.date(l.from) }, { title: "Until", value: (l) => l.until || kit.day(1), show: (l) => (l.until ? kit.date(l.until) : kit.badge("Has it now", "main")) }],
});

function itemPage([id, part = "details"], d) {
  const i = itemOf(id) || d.items.find((x) => x.holder);
  return kit.head({ path: [["Equipment", "equipment"]], title: i.name, after: ` ${i.holder ? kit.badge("Given out", "main") : kit.badge("Free", "good")}`, text: `Number ${kit.esc(i.number)}`, req: "REQ-3", acts: [
    { title: "Edit", icon: "edit", open: "item", arg: i.id },
    i.holder ? { title: "Take back", icon: "check", look: "main", do: "back", arg: i.id } : { title: "Give out", icon: "right", look: "main", open: "give", arg: i.id }] })
    + kit.tabs({ now: part, items: [{ id: "details", title: "Details", to: `item/${i.id}` }, { id: "history", title: "Who had it", count: i.loans.length, to: `item/${i.id}/history` }] })
    + (part === "history" ? loansOf(i) : kit.card({ title: i.holder ? `${i.holder} has it` : "It's free", body: kit.facts([["Number", kit.esc(i.number)], ["Kind", i.kind], ["Note", kit.esc(i.note || "None")]]) }));
}
const mineOf = (who) => (_, d) => kit.head({ title: "My equipment", text: "What the company has given you.", req: "REQ-5" })
  + kit.table({ id: "mine", label: "My equipment", rows: d.items.filter((i) => i.holder === who), few: "Nobody has more than a few dozen items", find: "Search by number or name", search: ["number", "name"], sort: { by: "Number" }, name: (i) => i.number,
    empty: { icon: "layers", title: "You have no equipment", text: "What you get shows here." }, columns });
