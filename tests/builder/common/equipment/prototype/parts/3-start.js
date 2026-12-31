kit.app({
  name: "Stockroom", mark: kit.icon("layers", 19), language: "en-GB", colour: "#0f766e", data: makeData, start: "equipment",
  who: {
    admin: { title: "Admin", role: "Admin", name: "Asha Rao", home: "equipment", menu: [{ items: [{ page: "equipment", icon: "layers", title: "Equipment", phone: true }, { page: "mine", icon: "user", title: "My equipment", phone: true }] }] },
    member: { title: "Member", role: "Member", name: "Ben Okafor", home: "mine", menu: [{ items: [{ page: "mine", icon: "user", title: "My equipment", phone: true }] }] },
  },
  pages: {
    equipment: { title: "Equipment", who: "admin", view: equipmentPage },
    item: { title: "One item", who: "admin", under: "equipment", view: itemPage },
    mine: { title: "My equipment", who: ["admin", "member"], view: minePage },
  },
  over: {
    item: (id) => {
      const i = itemOf(id);
      return { panel: true, title: i ? "Edit the item" : "Add an item", form: "item", save: i ? "Save" : "Add", req: "REQ-1", body: kit.form({ id: "item", values: i ? { number: i.number, name: i.name, kind: i.kind, note: i.note } : {},
        fields: [{ name: "number", title: "Number" }, { name: "name", title: "Name" }, { name: "kind", title: "Kind", type: "select", options: KINDS }, { name: "note", title: "Note", type: "long", free: true }],
        save: (v) => { if (i) Object.assign(i, v); else kit.data.items.unshift({ id: `i${kit.data.items.length + 1}`, holder: "", ...v }); kit.toast(`${v.number} is ${i ? "saved" : "added"}`); } }) };
    },
    give: (id) => ({ panel: true, title: `Give out ${itemOf(id).number}`, form: "give", save: "Give it", req: "REQ-3", body: kit.form({ id: "give", fields: [{ name: "who", title: "Person", type: "select", options: TEAM }],
      save: (v) => { itemOf(id).holder = v.who; kit.toast(`${v.who} has it now`); } }) }),
  },
  does: { back: (id) => { const i = itemOf(id), who = i.holder; i.holder = ""; kit.toast(`${i.number} is back`, { undo: () => { i.holder = who; } }); } },
  tries: [],
  paths: [{ title: "Add an item", start: "equipment", steps: ["click: Add an item", "type: Number = EQ-9001", "type: Name = ThinkPad 14", "click: Add", "see: EQ-9001 is added"] }],
});
