/* What the owner of the workshop sees. */
const { esc, number, money, date, time, near, ago, badge, button } = kit;
const repair = (id) => kit.data.repairs.find((x) => x.id === id);
const sum = (list) => list.reduce((n, x) => n + x.price, 0);
const between = (list, from, to) => list.filter((x) => kit.apart(x.at) > -from && kit.apart(x.at) <= -to);
const state = (x) => badge(x.state, TONE[x.state]);
const by = (list, s) => list.filter((x) => x.service === s).length;
/* What comes next for a repair: the button that the owner sees first. */
const NEXT = { Booked: ["Begin work", "In work"], "In work": ["Mark as ready", "Ready"], "Waits for a part": ["The part is here", "In work"], Ready: ["Picked up and paid", "Picked up"] };
const link = (to, text) => `<a class="k-link" href="${kit.href(to)}">${esc(text)}</a>`;
const write = (c) => [["Email", `<a class="k-link" href="mailto:${esc(c.email)}">${esc(c.email)}</a>`], ["Phone", `<a class="k-link" href="tel:${esc(c.phone.replaceAll(" ", ""))}">${esc(c.phone)}</a>`]];

function overview(_, d) {
  const weeks = Number(kit.picked("range", "12")), done = d.repairs.filter((x) => x.paid);
  const labels = Array.from({ length: weeks }, (_x, i) => date(kit.day(-7 * (weeks - 1 - i))).replace(/ \d{4}$/, ""));
  const per = (of) => labels.map((_l, i) => of(between(done, 7 * (weeks - i), 7 * (weeks - 1 - i))));
  const month = between(done, 30, 0), before = between(done, 60, 30), ready = d.repairs.filter((x) => x.state === "Ready"), waits = d.repairs.filter((x) => x.state === "Waits for a part");
  const days = (list) => list.length / 22, today = d.repairs.filter((x) => kit.apart(x.at) === 0).sort((a, b) => a.at - b.at);
  const shares = [...d.services].map((s) => ({ title: s.name, value: by(month, s) })).sort((a, b) => b.value - a.value), rest = shares.slice(3).reduce((n, x) => n + x.value, 0);
  return kit.head({ title: "Good morning, Jonas", text: `${date(kit.day(0))}. ${today.length} bikes are on today's list.`, req: "REQ-7", acts: [kit.pick({ id: "range", label: "Time", options: [["12", "12 weeks"], ["26", "26 weeks"]] }), { title: "New repair", icon: "plus", look: "main", open: "repair" }] })
    + kit.grid(
      kit.stat({ title: "Taken in 30 days", icon: "coin", value: money(sum(month)), change: sum(month) - sum(before), show: money, text: "on the 30 days before", trend: per(sum).slice(-10) }),
      kit.stat({ title: "Repairs in 30 days", icon: "list", value: number(month.length), change: month.length - before.length, text: "on the 30 days before", trend: per((l) => l.length).slice(-10) }),
      kit.stat({ title: "Repairs a day", icon: "pulse", value: number(Math.round(days(month) * 10) / 10), text: "on a working day" }),
      kit.stat({ title: "Ready to be picked up", icon: "check", value: number(ready.length), text: `${money(sum(ready))} still to be paid` }),
    )
    + kit.grid(
      kit.card({ size: "w8", title: "Today", text: "By the time they come in", flush: true, body: kit.table({ id: "today", bare: true, short: true, label: "Today", rows: today, to: (x) => `repair/${x.id}`, columns: [{ title: "Bike", still: true, value: (x) => x.bike, show: (x) => `${esc(x.bike)}<small>${esc(x.customer.name)}</small>` }, { title: "Time", still: true, value: (x) => +x.at, show: (x) => time(x.at) }, { title: "Work", still: true, value: (x) => x.service.name }, { title: "State", still: true, value: (x) => x.state, show: state }] }) }),
      kit.card({ size: "w4", title: "Needs you", text: "The oldest first", flush: true, body: kit.todo([
        { icon: "warning", tone: "bad", title: `${waits.length} bikes wait for a part`, text: "Ask the supplier, or tell the customer", acts: [{ title: "See", small: true, to: "repairs/Waits for a part" }] },
        { icon: "clock", tone: "warn", title: `${ready.filter((x) => kit.apart(x.at) < -3).length} bikes stand here for days`, text: "Ready, but nobody came", acts: [{ title: "See", small: true, to: "repairs/Ready" }] },
        { icon: "calendar", title: "Closed on Saturday", text: "Two customers asked for it this week", acts: [{ title: "Hours", small: true, to: "workshop/hours" }] },
      ]) }),
      kit.chart({ id: "taken", size: "w8", title: "Money taken", text: "Repairs that were picked up and paid, each week", labels, series: [{ title: "Taken", values: per(sum) }], kind: "bars", last: true, show: money, height: 240 }),
      kit.card({ size: "w4", title: "What people had done", text: `The ${number(month.length)} paid repairs of the last 30 days`, body: kit.split({ parts: [...shares.slice(0, 3), { title: "Other work", value: rest }] }) }),
    );
}

/* One table for all repairs, and for those of one customer. */
const repairTable = (id, rows, { view, mine, few, req } = {}) => kit.table({
  id, req, few, view, label: "Repairs", rows, search: ["number", "bike", (x) => x.customer.name], find: mine ? "Search by number or bike" : "Search by number, bike or customer", name: (x) => x.number, sort: { by: "Day", down: true },
  views: mine ? undefined : [{ title: "Today", of: (x) => kit.apart(x.at) === 0, sort: { by: "Day" } }, ...["Booked", "In work", "Waits for a part", "Ready", "Picked up"].map((title) => ({ title, of: (x) => x.state === title, tone: title === "Waits for a part" ? "bad" : "", sort: title === "Booked" ? { by: "Day" } : undefined })), { title: "All" }],
  to: (x) => `${mine === "customer" ? "my-repair" : "repair"}/${x.id}`, empty: { title: "No repairs yet", text: "A repair shows here as soon as it's booked.", icon: "list" },
  filters: mine ? undefined : [{ title: "Work", of: (x) => x.service.name }, { title: "Time", of: (x) => { const n = kit.apart(x.at); return n >= 0 ? "Today and later" : n > -31 ? "Last 30 days" : "Older"; }, options: ["Today and later", "Last 30 days", "Older"] }],
  columns: [
    { title: "Bike", value: (x) => x.bike, show: (x) => `${esc(x.bike)}<small>${x.number}</small>` }, ...(mine ? [] : [{ title: "Customer", value: (x) => x.customer.name }]), { title: "Work", value: (x) => x.service.name },
    { title: "Day", value: (x) => +x.at, show: (x) => `${near(x.at)}, ${time(x.at)}` }, { title: "Price", right: true, value: (x) => x.price, show: (x) => money(x.price) }, { title: "State", value: (x) => STATES.indexOf(x.state), show: state },
  ],
  ...(mine ? {} : { bulk: [{ title: "Mark as ready", icon: "check", do: "ready" }], acts: (x) => [{ title: "Open", icon: "right", to: `repair/${x.id}` }, ...(NEXT[x.state] ? [{ title: NEXT[x.state][0], icon: "check", do: "move", arg: `${x.id}|${NEXT[x.state][1]}` }] : []), ...(["Booked", "In work", "Waits for a part"].includes(x.state) ? ["-", { title: "Cancel the repair", icon: "block", danger: true, open: "cancel", arg: x.id }] : [])] }),
});
const repairs = ([view], d) => kit.head({ title: "Repairs", text: "Every repair, from the booking to the pick-up.", acts: [{ title: "New repair", icon: "plus", look: "main", open: "repair" }] }) + repairTable("repairs", d.repairs, { view, req: "REQ-3" });

/* One clear sentence about where the bike is. */
const told = (x) => ({
  Booked: `Bring the bike ${near(x.at) === "Tomorrow" ? "tomorrow" : `on ${date(x.at)}`} at ${time(x.at)}.`, "In work": "We work on it. It's probably ready today by 18:00.", "Waits for a part": `A part is on its way. It's probably ready on ${date(kit.day(3))}.`,
  Ready: "It's ready, and can be picked up until 18:00.", "Picked up": "It's done, picked up and paid.", Cancelled: "This repair was cancelled.",
})[x.state];
const oneRepair = (own) => ([id], d) => {
  const x = d.repairs.find((y) => y.id === id) || d.repairs.find((y) => (own ? y.customer === d.me && y.state === "Ready" : y.state === "Waits for a part")) || d.repairs[0];
  const late = (hours) => new Date(Math.min(+x.at + hours * 3600000, Date.now() - 600000)), c = x.customer;
  const steps = [["Booked", x.made], ["In work", x.at], ...(x.state === "Waits for a part" ? [["Waits for a part", late(1)]] : []), ["Ready", late(3)], ["Picked up", late(6)]], at = steps.findIndex(([name]) => name === x.state);
  const next = NEXT[x.state], open = ["Booked", "In work", "Waits for a part"].includes(x.state);
  return kit.head({ path: [[own ? "My repairs" : "Repairs", own ? "mine" : "repairs"]], title: x.bike, after: ` ${state(x)}`, text: `${x.number}, ${esc(x.service.name)}`, req: "REQ-4",
    acts: own ? [x.state === "Booked" && { title: "Cancel the repair", icon: "block", open: "cancel", arg: x.id }] : [open && kit.menu({ id: "repair-more", title: "More", items: () => [x.state === "In work" && { title: "It waits for a part", icon: "clock", do: "move", arg: `${x.id}|Waits for a part` }, { title: "Cancel the repair", icon: "block", danger: true, open: "cancel", arg: x.id }].filter(Boolean) }), next && { title: next[0], icon: "check", look: "main", do: "move", arg: `${x.id}|${next[1]}` }] })
    + kit.note({ icon: x.state === "Ready" ? "check" : "info", tone: x.state === "Waits for a part" ? "warn" : undefined, text: `${told(x)}${own && open ? " We write to you when it's ready." : ""}` })
    + kit.grid(
      kit.card({ size: "w7", title: "What happens with it", body: x.state === "Cancelled" ? kit.facts([["Booked", `${near(x.made)}, ${time(x.made)}`], ["Was planned for", `${near(x.at)}, ${time(x.at)}`]]) : `<ol class="steps">${steps.map(([name, when], i) => `<li class="${i < at ? "done" : i === at ? "now" : ""}"><i>${i <= at ? kit.icon("check", 14) : ""}</i><b>${name}</b><span>${i <= at ? `${near(when)}, ${time(when)}` : name === "In work" ? `Planned for ${date(x.at)}` : ""}</span></li>`).join("")}</ol>` }),
      `<div class="w5 pile">${own ? kit.card({ title: "Where to go", body: kit.facts([["Workshop", "Harbour Bikes, Quay 4"], ["Open", "Monday to Friday, 08:00 to 18:00"], ["Phone", link("my-repair", "0151 555 0100")]]) }) : kit.card({ title: c.name, body: kit.facts([...write(c), ["Repairs so far", link(`customer/${c.id}/repairs`, number(d.repairs.filter((y) => y.customer === c).length))]]) })}${kit.card({ title: "Price", body: kit.facts([[x.service.name, money(x.service.price)], x.extra && ["Parts, agreed with the customer", money(x.extra)], ["In all", `<b>${money(x.price)}</b>`], ["Paid", x.paid ? "Yes, by card" : "When it's picked up"]].filter(Boolean)) })}</div>`,
    );
};

const customers = (_, d) => kit.head({ title: "Customers", text: "Everyone who has booked a repair. Open one to see the bikes and the money." }) + kit.table({
  id: "customers", req: "REQ-5", label: "Customers", rows: d.customers.map((c) => ({ ...c, count: d.repairs.filter((x) => x.customer.id === c.id).length })), size: 50, search: ["name", "email", "phone"], find: "Search by name, email or phone", name: (c) => c.name, sort: { by: "Repairs", down: true }, to: (c) => `customer/${c.id}`,
  views: [{ title: "All" }, { title: "New this month", of: (c) => kit.apart(c.since) > -30 }, { title: "Blocked", of: (c) => c.blocked }],
  columns: [{ title: "Customer", value: (c) => c.name, show: (c) => kit.person(c.name, c.email, c.photo) }, { title: "Phone", value: (c) => c.phone }, { title: "Repairs", right: true, value: (c) => c.count }, { title: "Since", value: (c) => +c.since, show: (c) => date(c.since) }, { title: "Status", value: (c) => String(c.blocked), show: (c) => badge(c.blocked ? "Blocked" : "Active", c.blocked ? "bad" : "good") }],
  filters: [{ title: "Repairs", of: (c) => (c.count > 5 ? "More than 5" : c.count > 1 ? "2 to 5" : "0 or 1"), options: ["0 or 1", "2 to 5", "More than 5"] }],
});
function customer([id, tab = "overview"], d) {
  const c = d.customers.find((x) => x.id === id) || d.me, own = d.repairs.filter((x) => x.customer === c), paid = own.filter((x) => x.paid), last = own.find((x) => x.at < new Date() && x.state !== "Cancelled"), soon = own.filter((x) => x.state === "Booked").at(-1), to = (t) => `customer/${c.id}/${t}`;
  const parts = {
    overview: () => kit.grid(
      kit.stat({ size: "w4 half", title: "Repairs", icon: "list", value: number(own.length), text: `since ${date(c.since)}` }), kit.stat({ size: "w4 half", title: "Paid so far", icon: "coin", value: money(sum(paid)), text: "in all" }), kit.stat({ size: "w4 half", title: "Last visit", icon: "calendar", value: last ? near(last.at) : "–", text: last?.service.name || "Never here" }),
      kit.card({ size: "w5", title: "Contact", body: kit.facts([...write(c), ["Customer since", date(c.since)], ["Next booking", soon ? link(`repair/${soon.id}`, `${near(soon.at)}, ${time(soon.at)}`) : "None"]]) }),
      kit.table({ id: `last-${c.id}`, box: "w7", short: true, label: "Latest repairs", rows: own.slice(0, 5), to: (x) => `repair/${x.id}`, empty: { title: "No repairs yet" }, columns: [{ title: "Latest repairs", still: true, value: (x) => x.bike }, { title: "Day", still: true, value: (x) => +x.at, show: (x) => near(x.at) }, { title: "State", still: true, value: (x) => x.state, show: state }] }),
    ),
    repairs: () => repairTable(`of-${c.id}`, own, { mine: "owner", few: "One customer has only a few repairs" }),
  };
  return kit.head({ path: [["Customers", "customers"]], title: c.name, lead: kit.face(c.name), text: `${badge(c.blocked ? "Blocked" : "Active", c.blocked ? "bad" : "good")}`, req: "REQ-5", acts: [kit.menu({ id: "customer-more", title: "More", items: () => [{ title: c.blocked ? "Unblock" : "Block", icon: "block", danger: !c.blocked, ...(c.blocked ? { do: "block" } : { open: "block" }), arg: c.id }] })] })
    + kit.tabs({ now: tab, items: [{ id: "overview", title: "Overview", to: to("overview") }, { id: "repairs", title: "Repairs", count: own.length, to: to("repairs") }] }) + parts[tab]();
}

const services = (_, d) => kit.head({ title: "Prices", text: "What people can book. A new price counts for new bookings only.", acts: [{ title: "New service", icon: "plus", look: "main", open: "service" }] })
  + kit.offers(d.services.filter((s) => s.on).map((s) => ({
    title: s.name, star: s.star, price: money(s.price), per: `about ${s.minutes} minutes`, text: s.about, req: "REQ-8", facts: [["Paid repairs in 30 days", number(by(between(d.repairs.filter((x) => x.paid), 30, 0), s))]],
    menu: kit.menu({ id: `service-${s.id}`, label: `More for ${s.name}`, items: () => [{ title: "Edit", icon: "edit", open: "service", arg: s.id }, { title: s.star ? "Don't recommend any more" : "Recommend this", icon: "star", do: "recommend", arg: s.star ? "" : s.id }, "-", { title: "Take off the list", icon: "archive", danger: true, do: "withdraw", arg: s.id }] }),
    act: { title: "Edit", icon: "edit", open: "service", arg: s.id },
  })))
  + (d.services.some((s) => !s.on) ? kit.card({ title: "Off the list", text: "Nobody can book these.", body: kit.rows(d.services.filter((s) => !s.on).map((s) => ({ title: s.name, text: money(s.price), control: button({ title: "Put back", small: true, do: "putBack", arg: s.id }) }))) }) : "");

const PARTS = {
  hours: (d) => kit.card({ title: "Opening days", text: "People can book only on these days.", req: "REQ-9", body: kit.rows(Object.entries(d.hours).map(([name, on]) => ({ title: name, text: on ? "08:00 to 18:00" : "Closed", control: kit.toggle({ on, label: name, do: "openOn", arg: name }) }))) }),
  account: (d) => kit.card({ title: "About you", body: profile("owner-me", d.owner, "ownerPhoto") }) + kit.card({ title: "Your sign-in", body: kit.facts([["Email", "jonas@example.com"], ["Password", "Changed 41 days ago"], ["Signed in on", "2 devices"]]) }),
};
const workshop = ([tab = "hours"], d) => kit.head({ title: "Settings", text: "What counts for the whole workshop." }) + kit.sections({ now: tab, items: [{ id: "hours", icon: "calendar", title: "Opening days", to: "workshop/hours" }, { id: "account", icon: "person", title: "Your profile", to: "workshop/account" }], body: PARTS[tab](d) });
