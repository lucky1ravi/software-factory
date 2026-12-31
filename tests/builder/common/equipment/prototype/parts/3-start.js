kit.app({
  name: "Stockroom", mark: kit.icon("layers", 19), language: "en-GB", colour: "#0f766e", data: makeData, start: "equipment",
  who: {
    admin: { title: "Admin", role: "Admin", name: "Asha Rao", home: "equipment", menu: [{ items: [{ page: "overview", icon: "chart", title: "Overview", phone: true }, { page: "equipment", icon: "layers", title: "Equipment", phone: true }, { page: "mine", icon: "user", title: "My equipment", phone: true }] }] },
    member: { title: "Member", role: "Member", name: "Ben Okafor", home: "own", menu: [{ items: [{ page: "own", icon: "user", title: "My equipment", phone: true }] }] },
  },
  pages: {
    overview: { title: "Overview", who: "admin", view: overviewPage },
    equipment: { title: "Equipment", who: "admin", view: equipmentPage },
    item: { title: "One item", who: "admin", under: "equipment", view: itemPage },
    "item-history": { title: "One item: who had it", of: "item", args: ["i1", "history"] },
    mine: { title: "My equipment", who: "admin", view: mineOf("Asha Rao") },
    own: { of: "mine", who: "member", view: mineOf("Ben Okafor") },
  },
  over: {
    item: (id) => {
      const i = itemOf(id);
      return { panel: true, title: i ? "Edit the item" : "Add an item", form: "item", save: i ? "Save" : "Add", req: "REQ-1", body: kit.form({ id: "item", values: i ? { number: i.number, name: i.name, kind: i.kind, note: i.note } : {},
        fields: [{ name: "number", title: "Number" }, { name: "name", title: "Name" }, { name: "kind", title: "Kind", type: "select", options: KINDS }, { name: "note", title: "Note", type: "long", free: true }],
        save: (v) => { if (i) Object.assign(i, v); else kit.data.items.unshift({ id: `i${kit.data.items.length + 1}`, holder: "", loans: [], ...v }); kit.toast(`${v.number} is ${i ? "saved" : "added"}`); } }) };
    },
    give: (id) => ({ panel: true, title: `Give out ${itemOf(id).number}`, form: "give", save: "Give it", req: "REQ-3", body: kit.form({ id: "give", fields: [{ name: "who", title: "Person", type: "select", options: TEAM }],
      save: (v) => { const i = itemOf(id); i.holder = v.who; i.loans.unshift({ who: v.who, from: new Date(), until: null }); kit.toast(`${v.who} has it now`); } }) }),
  },
  does: { back: (id) => { const i = itemOf(id), who = i.holder; i.holder = ""; i.loans[0].until = new Date(); kit.toast(`${i.number} is back`, { undo: () => { i.holder = who; i.loans[0].until = null; } }); } },
  tries: [],
  paths: [{ title: "Add an item", start: "equipment", steps: ["click: Add an item", "type: Number = EQ-9001", "type: Name = ThinkPad 14", "choose: Kind = Laptop", "click: Add", "see: EQ-9001 is added"] }],
});
