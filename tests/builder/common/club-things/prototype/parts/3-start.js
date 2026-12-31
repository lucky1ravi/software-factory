const thingOf = (id) => kit.data.things.find((t) => t.id === id);
kit.app({
  name: "Club things", mark: kit.icon("layers", 19), language: "en-GB", colour: "#1d4ed8", data: makeData, start: "things",
  who: { keeper: { title: "Keeper", role: "Keeper", name: "Keeper", home: "things", menu: [{ items: [{ page: "things", icon: "layers", title: "Things", phone: true }, { page: "loans", icon: "clock", title: "Loans", phone: true }] }] } },
  pages: {
    things: { title: "Things", who: "keeper", view: thingsPage },
    thing: { title: "One thing", who: "keeper", under: "things", view: thingPage },
    loans: { title: "Loans", who: "keeper", view: loansPage },
  },
  over: {
    thing: (id) => {
      const t = thingOf(id);
      return { panel: true, title: t ? "Edit the thing" : "Add a thing", form: "thing", save: t ? "Save" : "Add", req: "REQ-1", body: kit.form({ id: "thing", values: t ? { name: t.name, place: t.place, note: t.note } : {}, fields: [{ name: "name", title: "Name" }, { name: "place", title: "Place" }, { name: "note", title: "Note", type: "long", free: true }],
        save: (v) => { if (t) Object.assign(t, v); else kit.data.things.unshift({ id: `t${kit.data.things.length + 1}`, loans: [], ...v }); kit.toast(`${v.name} is ${t ? "saved" : "added"}`); } }) };
    },
    lend: (id) => ({ panel: true, title: `Lend ${thingOf(id).name}`, form: "lend", save: "Lend it", req: "REQ-3", body: kit.form({ id: "lend", fields: [{ name: "who", title: "Borrower" }, { name: "until", title: "Back by", type: "date" }],
      save: (v) => { thingOf(id).loans.unshift({ id: `l${Date.now()}`, who: v.who, from: kit.day(0), until: new Date(v.until), back: null }); kit.toast(`${v.who} has it now`); } }) }),
    remove: (id) => ({ title: `Delete ${thingOf(id).name}?`, body: kit.says(["Its earlier loans are deleted too.", "It can't be brought back."]), acts: [{ title: "Cancel", kit: "hide" }, { title: "Delete", look: "danger", do: "remove", arg: id }] }),
  },
  does: {
    back: (id) => { const l = loanNow(thingOf(id)); l.back = kit.day(0); kit.toast(`${thingOf(id).name} is back`, { undo: () => { l.back = null; } }); },
    remove: (id) => { const t = thingOf(id); kit.data.things = kit.data.things.filter((x) => x !== t); kit.go("things"); kit.toast(`${t.name} is deleted`); },
  },
  tries: [],
  paths: [{ title: "Lend a thing", start: "things", steps: ["click: Add a thing", "type: Name = Big drum", "type: Place = Shed", "click: Add", "see: Big drum is added"] }],
});
