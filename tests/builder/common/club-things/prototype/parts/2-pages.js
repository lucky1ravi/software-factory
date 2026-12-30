/* The three pages of the keeper. */
const stateBadge = (t) => kit.badge(stateOf(t) === "In" ? "In the club room" : stateOf(t), TONES[stateOf(t)]);
const views = [["All", () => true], ["In", (t) => stateOf(t) === "In"], ["Lent", (t) => stateOf(t) === "Lent"], ["Late", (t) => stateOf(t) === "Late"]].map(([title, of]) => ({ title, of, tone: title === "Late" ? "bad" : "" }));

const thingsPage = (_, d) => kit.head({ title: "Things", text: "Everything that the club owns, and who has it.", req: "REQ-2", acts: [{ title: "Add a thing", icon: "plus", look: "main", open: "thing" }] })
  + kit.table({
    id: "things", label: "Things", rows: d.things, views, find: "Search by name, place or borrower", search: ["name", "place", (t) => loanNow(t)?.who || ""], sort: { by: "Thing" }, name: (t) => t.name, to: (t) => `thing/${t.id}`,
    filters: [{ title: "Place", of: (t) => t.place }], empty: { icon: "layers", title: "No things yet", text: "Add the first one." },
    columns: [
      { title: "Thing", value: (t) => t.name }, { title: "Place", value: (t) => t.place }, { title: "Where it is", value: stateOf, show: stateBadge },
      { title: "Borrower", value: (t) => loanNow(t)?.who || "" }, { title: "Back by", value: (t) => +(loanNow(t)?.until || 0), show: (t) => (loanNow(t) ? kit.date(loanNow(t).until) : "") },
    ],
  });

const loanTable = (id, rows, whole) => kit.table({
  id, label: "Loans", rows, find: whole ? "Search by thing or borrower" : "Search by borrower", search: ["who", (l) => l.thing || ""], sort: { by: "From", down: true }, name: (l) => l.who, few: whole ? undefined : "One thing has a few loans",
  filters: whole ? [{ title: "State", of: (l) => (l.back ? "Came back" : "Still out") }] : undefined,
  empty: { icon: "clock", title: "No loans yet", text: "A loan shows here as soon as something is lent." },
  columns: [
    ...(whole ? [{ title: "Thing", value: (l) => l.thing, show: (l) => `<a class="k-link" href="${kit.href(`thing/${l.of}`)}">${kit.esc(l.thing)}</a>` }] : []),
    { title: "Borrower", value: (l) => l.who }, { title: "From", value: (l) => +l.from, show: (l) => kit.date(l.from) }, { title: "Until", value: (l) => +l.until, show: (l) => kit.date(l.until) },
    { title: "Came back", value: (l) => +(l.back || 9e15), show: (l) => (l.back ? kit.date(l.back) : kit.badge("Still out", kit.apart(l.until) < 0 ? "bad" : "main")) },
  ],
});

function thingPage([id], d) {
  const t = d.things.find((x) => x.id === id) || d.things.find((x) => loanNow(x)), l = loanNow(t);
  return kit.head({ path: [["Things", "things"]], title: t.name, after: ` ${stateBadge(t)}`, text: `Kept in: ${kit.esc(t.place)}`, req: "REQ-3", acts: [
    { title: "Edit", icon: "edit", open: "thing", arg: t.id }, { title: "Delete", icon: "trash", open: "remove", arg: t.id },
    l ? { title: "Take back", icon: "check", look: "main", do: "back", arg: t.id } : { title: "Lend", icon: "right", look: "main", open: "lend", arg: t.id }] })
    + kit.grid(
      kit.card({ size: "w4", title: l ? `${l.who} has it` : "It's in the club room", body: kit.facts([...(l ? [["Lent on", kit.date(l.from)], ["Back by", kit.date(l.until)]] : []), ["Place", kit.esc(t.place)], ["Note", kit.esc(t.note || "None")]]) }),
      kit.card({ size: "w8", title: "Its loans", flush: true, body: loanTable("own", t.loans) }),
    );
}
const loansPage = (_, d) => kit.head({ title: "Loans", text: "Every loan of every thing, the newest first.", req: "REQ-6" })
  + loanTable("loans", d.things.flatMap((t) => t.loans.map((l) => ({ ...l, thing: t.name, of: t.id }))), true);
