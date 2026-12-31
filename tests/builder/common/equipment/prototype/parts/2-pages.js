/* The pages of the admin, and the one for everybody. */
const views = [["All", () => true], ["Free", (i) => !i.holder], ["Given out", (i) => i.holder]].map(([title, of]) => ({ title, of }));
const columns = [{ title: "Number", value: (i) => i.number }, { title: "Name", value: (i) => i.name }, { title: "Kind", value: (i) => i.kind }];

const equipmentPage = (_, d) => kit.head({ title: "Equipment", text: "Everything that the company owns, and who has it.", req: "REQ-2", acts: [{ title: "Add an item", icon: "plus", look: "main", open: "item" }] })
  + kit.table({
    id: "equipment", label: "Equipment", rows: d.items, views, find: "Search by number, name or person", search: ["number", "name", "holder"], sort: { by: "Number" }, name: (i) => i.number, to: (i) => `item/${i.id}`,
    filters: [{ title: "Kind", of: (i) => i.kind }], empty: { icon: "layers", title: "No equipment yet", text: "Add the first item." },
    columns: [...columns, { title: "Who has it", value: (i) => i.holder, show: holderOf }],
  });

function itemPage([id], d) {
  const i = itemOf(id) || d.items.find((x) => x.holder);
  return kit.head({ path: [["Equipment", "equipment"]], title: i.name, after: ` ${i.holder ? kit.badge("Given out", "main") : kit.badge("Free", "good")}`, text: `Number ${kit.esc(i.number)}`, req: "REQ-3", acts: [
    { title: "Edit", icon: "edit", open: "item", arg: i.id },
    i.holder ? { title: "Take back", icon: "check", look: "main", do: "back", arg: i.id } : { title: "Give out", icon: "right", look: "main", open: "give", arg: i.id }] })
    + kit.card({ title: i.holder ? `${i.holder} has it` : "It's free", body: kit.facts([["Number", kit.esc(i.number)], ["Kind", i.kind], ["Note", kit.esc(i.note || "None")]]) });
}
const minePage = (_, d) => kit.head({ title: "My equipment", text: "What the company has given you.", req: "REQ-5" })
  + kit.table({ id: "mine", label: "My equipment", rows: d.items.filter((i) => i.holder === "Ben Okafor"), find: "Search by number or name", search: ["number", "name"], sort: { by: "Number" }, name: (i) => i.number,
    empty: { icon: "layers", title: "You have no equipment", text: "What you get shows here." }, columns });
