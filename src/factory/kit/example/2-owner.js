/* What the owner of the workshop sees. */
const { esc, number, money, date, time, near, ago, badge, button } = kit;
const repair = (id) => kit.data.repairs.find((x) => x.id === id);
const sum = (list) => list.reduce((n, x) => n + x.price, 0);
const between = (list, from, to) => list.filter((x) => kit.apart(x.at) > -from && kit.apart(x.at) <= -to);
const state = (x) => badge(x.state, TONE[x.state]);

function overview(_, d) {
  const weeks = Number(kit.picked("range", "12")), done = d.repairs.filter((x) => x.paid);
  const labels = Array.from({ length: weeks }, (_x, i) => date(kit.day(-7 * (weeks - 1 - i))).replace(/ \d{4}$/, ""));
  const per = (of) => labels.map((_l, i) => of(between(done, 7 * (weeks - i), 7 * (weeks - 1 - i))));
  const month = between(done, 30, 0), before = between(done, 60, 30), ready = d.repairs.filter((x) => x.state === "Ready"), waits = d.repairs.filter((x) => x.state === "Waits for a part");
  const days = (list) => list.length / 22;
  return kit.head({ title: "Good morning, Jonas", text: `${date(kit.day(0))}. ${d.repairs.filter((x) => kit.apart(x.at) === 0).length} bikes are booked for today.`, req: "REQ-7", acts: [kit.pick({ id: "range", label: "Time", options: [["12", "12 weeks"], ["26", "26 weeks"]] }), { title: "New repair", icon: "plus", look: "main", open: "repair" }] })
    + kit.grid(
      kit.stat({ title: "Taken in 30 days", icon: "coin", value: money(sum(month)), change: sum(month) - sum(before), show: money, text: "on the 30 days before", trend: per(sum).slice(-10) }),
      kit.stat({ title: "Repairs in 30 days", icon: "list", value: number(month.length), change: month.length - before.length, text: "on the 30 days before", trend: per((l) => l.length).slice(-10) }),
      kit.stat({ title: "Repairs a day", icon: "pulse", value: number(Math.round(days(month) * 10) / 10), text: "on a working day" }),
      kit.stat({ title: "Ready to be picked up", icon: "check", value: number(ready.length), text: `${money(sum(ready))} still to be paid` }),
    )
    + kit.grid(
      kit.chart({ id: "taken", size: "w8", title: "Money taken", text: "Repairs that were picked up and paid, each week", labels, series: [{ title: "Taken", values: per(sum) }], kind: "bars", last: true, show: money, height: 240 }),
      kit.card({ size: "w4", title: "Needs you", text: "The oldest first", flush: true, body: kit.todo([
        { icon: "warning", tone: "bad", title: `${waits.length} bikes wait for a part`, text: "Ask the supplier, or tell the customer", acts: [{ title: "See", small: true, to: "repairs/Waits for a part" }] },
        { icon: "clock", tone: "warn", title: `${ready.filter((x) => kit.apart(x.at) < -3).length} bikes stand here for days`, text: "Ready, but nobody came", acts: [{ title: "See", small: true, to: "repairs/Ready" }] },
        { icon: "calendar", title: "Closed on Saturday", text: "Two customers asked for it this week", acts: [{ title: "Hours", small: true, to: "workshop/hours" }] },
      ]) }),
      kit.card({ size: "w5", title: "What people book", text: "Repairs of the last 30 days", body: kit.split({ parts: d.services.slice(0, 4).map((s) => ({ title: s.name, value: month.filter((x) => x.service === s).length })) }) }),
      kit.table({ id: "today", box: "w7", short: true, label: "Today", rows: d.repairs.filter((x) => kit.apart(x.at) === 0).sort((a, b) => a.at - b.at), to: (x) => `repair/${x.id}`, columns: [{ title: "Today", still: true, value: (x) => x.bike, show: (x) => `${esc(x.bike)}<small>${esc(x.customer.name)}</small>` }, { title: "Time", still: true, value: (x) => +x.at, show: (x) => time(x.at) }, { title: "Work", still: true, value: (x) => x.service.name }, { title: "State", still: true, value: (x) => x.state, show: state }] }),
    );
}

/* One table for all repairs, and for those of one customer. */
const repairTable = (id, rows, { view, mine, few, req } = {}) => kit.table({
  id, req, few, view, label: "Repairs", rows, search: ["number", "bike", (x) => x.customer.name], find: mine ? "Search by number or bike" : "Search by number, bike or customer", name: (x) => x.number, sort: { by: "Day", down: true },
  views: [{ title: "All" }, ...["Booked", "In work", "Waits for a part", "Ready"].map((title) => ({ title, of: (x) => x.state === title, tone: title === "Waits for a part" ? "bad" : "" }))],
  to: (x) => `${mine === "customer" ? "my-repair" : "repair"}/${x.id}`, empty: { title: "No repairs yet", text: "A repair shows here as soon as it's booked.", icon: "list" },
  filters: [{ title: "Work", of: (x) => x.service.name }, { title: "Time", of: (x) => { const n = kit.apart(x.at); return n >= 0 ? "Today and later" : n > -31 ? "Last 30 days" : "Older"; }, options: ["Today and later", "Last 30 days", "Older"] }],
  columns: [
    { title: "Repair", value: (x) => x.number }, ...(mine ? [] : [{ title: "Customer", value: (x) => x.customer.name, show: (x) => kit.person(x.customer.name) }]), { title: "Bike", value: (x) => x.bike }, { title: "Work", value: (x) => x.service.name },
    { title: "Day", value: (x) => +x.at, show: (x) => near(x.at) }, { title: "Price", right: true, value: (x) => x.price, show: (x) => money(x.price) }, { title: "State", value: (x) => STATES.indexOf(x.state), show: state },
  ],
  ...(mine ? {} : { bulk: [{ title: "Mark as ready", icon: "check", do: "ready" }], acts: (x) => [{ title: "Open", icon: "right", to: `repair/${x.id}` }, { title: "Mark as ready", icon: "check", do: "ready", arg: x.id }, "-", { title: "Cancel the repair", icon: "block", danger: true, open: "cancel", arg: x.id }] }),
});
const repairs = ([view], d) => kit.head({ title: "Repairs", text: "Every repair, from the booking to the pick-up.", acts: [{ title: "New repair", icon: "plus", look: "main", open: "repair" }] }) + repairTable("repairs", d.repairs, { view, req: "REQ-3" });

const oneRepair = (own) => ([id], d) => {
  const x = d.repairs.find((y) => y.id === id) || d.repairs.find((y) => (own ? y.customer === d.me : y.state === "In work"));
  const steps = ["Booked", "In work", "Ready", "Picked up"], at = x.state === "Waits for a part" ? 1 : steps.indexOf(x.state);
  return kit.head({ path: [[own ? "My repairs" : "Repairs", own ? "mine" : "repairs"]], title: `${x.number}, ${x.bike}`, after: ` ${state(x)}`, text: `${near(x.at)} at ${time(x.at)}`, req: "REQ-4",
    acts: own ? [x.state === "Booked" && { title: "Cancel", icon: "block", open: "cancel", arg: x.id }] : [["Booked", "In work", "Waits for a part"].includes(x.state) && { title: "Mark as ready", icon: "check", look: "main", do: "ready", arg: x.id }] })
    + (x.state === "Ready" ? kit.note({ icon: "check", title: "Ready.", text: own ? "Your bike waits for you, today until 18:00." : "The customer got a message." }) : "")
    + kit.grid(
      kit.card({ size: "w7", title: "What happened", body: kit.rows(steps.map((s, i) => ({ icon: i <= at ? "check" : "clock", title: s, text: i > at ? "Not yet" : ago(new Date(x.at - (3 - i) * 3600000)) }))) }),
      kit.card({ size: "w5", title: "Price", body: kit.facts([[x.service.name, money(x.service.price)], x.extra && ["Parts", money(x.extra)], ["In all", `<b>${money(x.price)}</b>`], ["Paid", x.paid ? "Yes, by card" : "When it's picked up"], !own && ["Customer", `<a class="k-link" href="${kit.href(`customer/${x.customer.id}`)}">${esc(x.customer.name)}</a>`]]) }),
    );
};

const customers = (_, d) => kit.head({ title: "Customers", text: "Everyone who has booked a repair. Open one to see the bikes and the money." }) + kit.table({
  id: "customers", req: "REQ-5", label: "Customers", rows: d.customers.map((c) => ({ ...c, count: d.repairs.filter((x) => x.customer.id === c.id).length })), size: 50, search: ["name", "email", "phone"], find: "Search by name, email or phone", name: (c) => c.name, sort: { by: "Repairs", down: true }, to: (c) => `customer/${c.id}`,
  views: [{ title: "All" }, { title: "New this month", of: (c) => kit.apart(c.since) > -30 }, { title: "Blocked", of: (c) => c.blocked }],
  columns: [{ title: "Customer", value: (c) => c.name, show: (c) => kit.person(c.name, c.email) }, { title: "Phone", value: (c) => c.phone }, { title: "Repairs", right: true, value: (c) => c.count }, { title: "Since", value: (c) => +c.since, show: (c) => date(c.since) }, { title: "Status", value: (c) => String(c.blocked), show: (c) => badge(c.blocked ? "Blocked" : "Active", c.blocked ? "bad" : "good") }],
  filters: [{ title: "Repairs", of: (c) => (c.count > 5 ? "More than 5" : c.count > 1 ? "2 to 5" : "0 or 1"), options: ["0 or 1", "2 to 5", "More than 5"] }],
});
function customer([id, tab = "overview"], d) {
  const c = d.customers.find((x) => x.id === id) || d.me, own = d.repairs.filter((x) => x.customer === c), paid = own.filter((x) => x.paid), to = (t) => `customer/${c.id}/${t}`;
  const parts = {
    overview: () => kit.grid(
      kit.stat({ size: "w4 half", title: "Repairs", icon: "list", value: number(own.length), text: `since ${date(c.since)}` }), kit.stat({ size: "w4 half", title: "Paid so far", icon: "coin", value: money(sum(paid)), text: "in all" }), kit.stat({ size: "w4 half", title: "Last visit", icon: "calendar", value: own[0] ? near(own[0].at) : "–", text: own[0]?.service.name || "Never here" }),
      kit.card({ size: "w5", title: "Contact", body: kit.facts([["Email", esc(c.email)], ["Phone", esc(c.phone)], ["Customer since", date(c.since)]]) }),
      kit.table({ id: `last-${c.id}`, box: "w7", short: true, label: "Latest repairs", rows: own.slice(0, 5), to: (x) => `repair/${x.id}`, empty: { title: "No repairs yet" }, columns: [{ title: "Latest repairs", still: true, value: (x) => x.bike }, { title: "Day", still: true, value: (x) => +x.at, show: (x) => near(x.at) }, { title: "State", still: true, value: (x) => x.state, show: state }] }),
    ),
    repairs: () => repairTable(`of-${c.id}`, own, { mine: "owner", few: "One customer has only a few repairs" }),
  };
  return kit.head({ path: [["Customers", "customers"]], title: c.name, lead: kit.face(c.name), text: `${badge(c.blocked ? "Blocked" : "Active", c.blocked ? "bad" : "good")}`, req: "REQ-5", acts: [kit.menu({ id: "customer-more", title: "More", items: () => [{ title: c.blocked ? "Unblock" : "Block", icon: "block", danger: !c.blocked, do: "block", arg: c.id }] })] })
    + kit.tabs({ now: tab, items: [{ id: "overview", title: "Overview", to: to("overview") }, { id: "repairs", title: "Repairs", count: own.length, to: to("repairs") }] }) + parts[tab]();
}

const services = (_, d) => kit.head({ title: "Prices", text: "What people can book. A new price counts for new bookings only.", acts: [{ title: "New service", icon: "plus", look: "main", open: "service" }] })
  + kit.offers(d.services.filter((s) => s.on).map((s) => ({
    title: s.name, star: s.star, price: money(s.price), per: `about ${s.minutes} minutes`, text: s.about, req: "REQ-8", facts: [["Booked in 30 days", number(between(d.repairs, 30, 0).filter((x) => x.service === s).length)]],
    menu: kit.menu({ id: `service-${s.id}`, label: `More for ${s.name}`, items: () => [{ title: "Edit", icon: "edit", open: "service", arg: s.id }, { title: s.star ? "Don't recommend any more" : "Recommend this", icon: "star", do: "recommend", arg: s.star ? "" : s.id }, "-", { title: "Take off the list", icon: "archive", danger: true, do: "withdraw", arg: s.id }] }),
    act: { title: "Edit", icon: "edit", open: "service", arg: s.id },
  })));

const PARTS = {
  hours: (d) => kit.card({ title: "Opening days", text: "People can book only on these days.", req: "REQ-9", body: kit.rows(Object.entries(d.hours).map(([name, on]) => ({ title: name, text: on ? "08:00 to 18:00" : "Closed", control: kit.toggle({ on, label: name, do: "openOn", arg: name }) }))) }),
  account: () => kit.card({ title: "Your sign-in", body: kit.facts([["Email", "jonas@example.com"], ["Password", "Changed 41 days ago"], ["Signed in on", "2 devices"]]) }),
};
const workshop = ([tab = "hours"], d) => kit.head({ title: "Settings", text: "What counts for the whole workshop." }) + kit.sections({ now: tab, items: [{ id: "hours", icon: "calendar", title: "Opening days", to: "workshop/hours" }, { id: "account", icon: "person", title: "Your sign-in", to: "workshop/account" }], body: PARTS[tab](d) });
