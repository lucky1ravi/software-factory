/* What the owner of the workshop sees. */
const { esc, number, money, date, time, near, ago, badge, button } = kit;
const repair = (id) => kit.data.repairs.find((x) => x.id === id);
const sum = (list) => list.reduce((n, x) => n + x.price, 0);
const between = (list, from, to) => list.filter((x) => kit.apart(x.at) > -from && kit.apart(x.at) <= -to);
const state = (x) => badge(x.state, TONE[x.state]);
const by = (list, s) => list.filter((x) => x.service === s).length;
const some = (n, one, many) => `${number(n)} ${n === 1 ? one : many}`;
/* A day in the middle of a sentence: "today", "tomorrow", "on Monday" or "on 12 Jan 2027". */
const onDay = (at) => (/^(Today|Tomorrow|Yesterday)$/.test(near(at)) ? near(at).toLowerCase() : `on ${near(at)}`);
/* What comes next for a repair: the button that the owner sees first. */
const NEXT = { Booked: ["Begin work", "In work"], "In work": ["Mark as ready", "Ready"], "Waits for a part": ["The part is here", "In work"], Ready: ["Picked up and paid", "Picked up"] };
/* The steps that can be taken for several repairs at once: the state that it fits, and its action. */
const SEVERAL = [["Booked", "begin"], ["In work", "ready"]];
const link = (to, text) => `<a class="k-link" href="${kit.href(to)}">${esc(text)}</a>`;
const call = (phone) => `<a class="k-link" href="tel:${esc(phone.replaceAll(" ", ""))}">${esc(phone)}</a>`;
const write = (c) => [["Email", `<a class="k-link" href="mailto:${esc(c.email)}">${esc(c.email)}</a>`], ["Phone", call(c.phone)]];

function overview(_, d) {
  const weeks = Number(kit.picked("range", "12")), count = kit.picked("what", "money") === "repairs", done = d.repairs.filter((x) => x.paid), hour = new Date().getHours(), open = opens(d.hours, 0);
  // A week runs from Monday to Sunday. The last one is still running, so the small lines leave it out.
  const monday = -((kit.day(0).getDay() + 6) % 7), inWeek = Array.from({ length: weeks }, () => []);
  for (const x of done) { const back = Math.max(0, Math.ceil((monday - kit.apart(x.at)) / 7)); if (back < weeks) inWeek[weeks - 1 - back].push(x); }
  const labels = inWeek.map((_l, i) => (i === weeks - 1 ? "This week" : date(kit.day(monday - 7 * (weeks - 1 - i))).replace(/ \d{4}$/, "")));
  // Four weeks against the four weeks before: both have the same days of the week, so they can be compared.
  const month = between(done, 28, 0), before = between(done, 56, 28), workDays = (from, to) => Array.from({ length: from - to }, (_x, i) => -to - i).filter((n) => opens(d.hours, n)).length || 1;
  const aDay = Math.round((month.length / workDays(28, 0)) * 10) / 10, aDayBefore = Math.round((before.length / workDays(56, 28)) * 10) / 10, than = "on the 4 weeks before";
  const joined = (from, to) => d.customers.filter((c) => kit.apart(c.since) > -from && kit.apart(c.since) <= -to).length;
  const today = d.repairs.filter((x) => kit.apart(x.at) === 0 && x.state !== "Cancelled").sort((a, b) => a.at - b.at);
  const ready = d.repairs.filter((x) => x.state === "Ready"), waits = d.repairs.filter((x) => x.state === "Waits for a part"), work = d.repairs.filter((x) => x.state === "In work").sort((a, b) => a.at - b.at), long = ready.filter((x) => kit.apart(x.at) < -3).length;
  const next = openFrom(d.hours, 1), coming = d.repairs.filter((x) => x.state === "Booked" && kit.apart(x.at) === next).sort((a, b) => a.at - b.at), lost = d.repairs.filter(onClosedDay(d));
  const shares = [...d.services].map((s) => ({ title: s.name, value: by(month, s) })).sort((a, b) => b.value - a.value), rest = shares.slice(3).reduce((n, x) => n + x.value, 0);
  const needs = [
    lost.length && { icon: "warning", tone: "bad", title: `${some(lost.length, "repair is", "repairs are")} booked on a closed day`, text: "Call the customers, or open the day again", acts: [{ title: "See", small: true, to: "repairs/On a closed day" }] },
    waits.length && { icon: "clock", tone: "warn", title: `${some(waits.length, "bike waits", "bikes wait")} for a part`, text: "Ask the supplier, or tell the customer", acts: [{ title: "See", small: true, to: "repairs/Waits for a part" }] },
    work.length && { icon: "sliders", title: `${some(work.length, "bike is", "bikes are")} in work`, text: `${work.length > 1 ? "The oldest" : "It"} came in ${onDay(work[0].at)}`, acts: [{ title: "See", small: true, to: "repairs/In work" }] },
    ready.length && { icon: "check", tone: "good", title: `${some(ready.length, "bike is", "bikes are")} ready to be picked up`, text: `${money(sum(ready))} still to be paid${long ? `, ${long} for more than 3 days` : ""}`, acts: [{ title: "See", small: true, to: "repairs/Ready" }] },
    coming.length && { icon: "calendar", title: `${some(coming.length, "bike comes", "bikes come")} in ${onDay(kit.day(next))}`, text: `The first at ${time(coming[0].at)}`, acts: [{ title: "See", small: true, to: `repairs/${near(kit.day(next))}` }] },
  ].filter(Boolean);
  return kit.head({ title: `${hour < 12 ? "Good morning" : hour < 18 ? "Good afternoon" : "Good evening"}, ${d.owner.name.split(" ")[0]}`, text: `${date(kit.day(0))}. ${open ? `${some(today.length, "bike is", "bikes are")} on today's list.` : "The workshop is closed today."}`, req: "REQ-7" })
    + kit.grid(
      kit.stat({ title: "Taken in 4 weeks", icon: "coin", value: money(sum(month)), change: sum(month) - sum(before), show: money, text: than, trend: inWeek.map(sum).slice(-11, -1) }),
      kit.stat({ title: "Repairs in 4 weeks", icon: "list", value: number(month.length), change: month.length - before.length, text: than, trend: inWeek.map((l) => l.length).slice(-11, -1) }),
      kit.stat({ title: "Repairs a working day", icon: "pulse", value: number(aDay), change: Math.round((aDay - aDayBefore) * 10) / 10, text: than }),
      kit.stat({ title: "New customers in 4 weeks", icon: "addPerson", value: number(joined(28, 0)), change: joined(28, 0) - joined(56, 28), text: than }),
    )
    + kit.grid(
      kit.card({ size: "w8", title: "Today", text: "By the time they come in", flush: true, body: kit.table({ id: "today", bare: true, short: true, label: "Today", rows: today, to: (x) => `repair/${x.id}`, empty: { icon: "calendar", title: open ? "Nobody is booked for today" : "Closed today", text: next === null ? "" : `The next bikes come in ${onDay(kit.day(next))}.` }, columns: [{ title: "Bike", still: true, value: (x) => x.bike, show: (x) => `${esc(x.bike)}<small>${esc(x.customer.name)}</small>` }, { title: "Time", still: true, value: (x) => +x.at, show: (x) => time(x.at) }, { title: "Work", still: true, value: (x) => x.service.name }, { title: "State", still: true, value: (x) => x.state, show: state }] }) }),
      kit.card({ size: "w4 ahead", title: "Needs you", flush: true, body: needs.length ? kit.todo(needs) : kit.empty({ icon: "check", title: "Nothing needs you", text: "No bike is in work or waits for a part, and none stands here ready." }) }),
      // The owner asked for the money and for the number of repairs over time: one chart, and a switch in its head says which.
      kit.chart({ id: "taken", size: "w8", title: count ? "Repairs done" : "Money taken", text: "Picked up and paid, week by week. The last bar is this week so far.", acts: [kit.pick({ id: "what", label: "What the chart shows", options: [["money", "Money"], ["repairs", "Repairs"]] }), kit.pick({ id: "range", label: "Time", options: [["12", "12 weeks"], ["26", "26 weeks"]] })], labels, series: [count ? { title: "Repairs", values: inWeek.map((l) => l.length) } : { title: "Taken", values: inWeek.map(sum) }], kind: "bars", last: true, show: count ? number : money, height: 240 }),
      kit.card({ size: "w4", title: "What people had done", text: `The ${number(month.length)} paid repairs of the last 4 weeks`, body: kit.split({ parts: [...shares.slice(0, 3), { title: "Other work", value: rest }] }) }),
    );
}

/* One table for all repairs, and for those of one customer. On a phone a row has no room for everything. */
const repairTable = (id, rows, { view, mine, few, req } = {}) => {
  const d = kit.data, next = openFrom(d.hours, 1), lost = d.repairs.some(onClosedDay(d));
  return kit.table({
    id, req, few, view, label: "Repairs", rows, search: ["number", "bike", (x) => x.customer.name], find: mine ? "Search by number or bike" : "Search by number, bike or customer", name: (x) => x.number, sort: { by: "Day", down: true },
    views: mine ? undefined : [{ title: "Today", of: (x) => kit.apart(x.at) === 0, sort: { by: "Day" } }, ...(next === null ? [] : [{ title: near(kit.day(next)), of: (x) => x.state === "Booked" && kit.apart(x.at) === next, sort: { by: "Day" } }]), ...["Booked", "In work", "Waits for a part", "Ready", "Picked up"].map((title) => ({ title, of: (x) => x.state === title, tone: title === "Waits for a part" ? "bad" : "", sort: title === "Booked" ? { by: "Day" } : undefined })), ...(lost ? [{ title: "On a closed day", of: onClosedDay(d), tone: "bad", sort: { by: "Day" } }] : []), { title: "All" }],
    to: (x) => `${mine === "customer" ? "my-repair" : "repair"}/${x.id}`, empty: mine ? { title: "No repairs yet", text: "A repair shows here as soon as it's booked.", icon: "list" } : { title: "No repairs in this view", text: "Choose another view to see the others.", icon: "list" },
    filters: mine ? undefined : [{ title: "Work", of: (x) => x.service.name }, { title: "Time", of: (x) => { const n = kit.apart(x.at); return n >= 0 ? "Today and later" : n > -31 ? "Last 30 days" : "Older"; }, options: ["Today and later", "Last 30 days", "Older"] }, { title: "State", of: (x) => x.state, options: STATES }],
    columns: [
      { title: "Bike", value: (x) => x.bike, show: (x) => `${esc(x.bike)}<small>${x.number}</small>` }, ...(mine ? [] : [{ title: "Customer", value: (x) => x.customer.name }]), { title: "Work", off: !mine, value: (x) => x.service.name },
      { title: "Day", value: (x) => +x.at, show: (x) => (kit.apart(x.at) < -6 ? date(x.at) : `${near(x.at)}, ${time(x.at)}`) }, { title: "Price", right: true, value: (x) => x.price, show: (x) => money(x.price) }, { title: "State", value: (x) => STATES.indexOf(x.state), show: state },
    ],
    ...(mine ? {} : { bulk: (rows) => SEVERAL.map(([from, act]) => { const n = rows.filter((x) => x.state === from).length; return n && { title: `${NEXT[from][0]} (${n})`, icon: "check", do: act }; }), acts: (x) => [{ title: "Open", icon: "right", to: `repair/${x.id}` }, ...(NEXT[x.state] ? [{ title: NEXT[x.state][0], icon: "check", do: "move", arg: `${x.id}|${NEXT[x.state][1]}` }] : []), ...(["Booked", "In work", "Waits for a part"].includes(x.state) ? ["-", { title: "Cancel the repair", icon: "block", danger: true, open: "cancel", arg: `${x.id}|owner` }] : [])] }),
  });
};
const repairs = ([view], d) => kit.head({ title: "Repairs", text: "Every repair, from the booking to the pick-up." }) + repairTable("repairs", d.repairs, { view, req: "REQ-4" });

/* One clear sentence about where the bike is. Every day in it is a day on which the workshop is open. */
const told = (x, d, own = true) => {
  const hour = new Date().getHours(), open = opens(d.hours, 0) && hour < PLACE.until, next = openFrom(d.hours, 1), third = [1, 2].reduce((n) => (n === null ? n : openFrom(d.hours, n + 1)), next);
  const then = (n) => (n === null ? "as soon as we are open again" : onDay(kit.day(n)));
  const work = open && hour < 16 ? "today by 18:00" : `${then(next)} by 12:00`, fetch = open ? "today until 18:00" : `${then(next)} from 08:00`;
  // The customer is spoken to. The owner reads the same facts in the owner's words, and what the customer was told.
  return (own ? {
    Booked: `Bring the bike ${onDay(x.at)} at ${time(x.at)}.`, "In work": `We work on it. It's probably ready ${work}.`, "Waits for a part": `A part is on its way. It's probably ready ${then(third)}.`,
    Ready: `It's ready, and can be picked up ${fetch}.`, "Picked up": "It's done, picked up and paid.", Cancelled: "This repair was cancelled.",
  } : {
    Booked: `The bike is due ${onDay(x.at)} at ${time(x.at)}.`, "In work": `The customer was told: it's probably ready ${work}.`, "Waits for a part": `A part is on its way. The customer was told: it's probably ready ${then(third)}.`,
    Ready: `The customer can pick it up ${fetch}.`, "Picked up": "It's done, picked up and paid.", Cancelled: "This repair was cancelled.",
  })[x.state];
};
const oneRepair = (own) => ([id], d) => {
  const x = d.repairs.find((y) => y.id === id) || d.repairs.find((y) => (own ? y.customer === d.me && y.state === "Ready" : y.state === "Waits for a part")) || d.repairs[0];
  const c = x.customer, steps = ["Booked", "In work", ...(x.state === "Waits for a part" ? ["Waits for a part"] : []), "Ready", "Picked up"], at = steps.indexOf(x.state);
  const next = NEXT[x.state], open = ["Booked", "In work", "Waits for a part"].includes(x.state);
  return kit.head({ path: [[own ? "My repairs" : "Repairs", own ? "mine" : "repairs"]], title: x.bike, after: ` ${state(x)}`, text: `${x.number}, ${esc(x.service.name)}`, req: own ? "REQ-3" : "REQ-4",
    acts: own ? [x.state === "Booked" && { title: "Cancel the repair", icon: "block", open: "cancel", arg: x.id }] : [open && kit.menu({ id: "repair-more", title: "More", items: () => [x.state === "In work" && { title: "It waits for a part", icon: "clock", do: "move", arg: `${x.id}|Waits for a part` }, { title: "Cancel the repair", icon: "block", danger: true, open: "cancel", arg: `${x.id}|owner` }].filter(Boolean) }), next && { title: next[0], icon: "check", look: "main", do: "move", arg: `${x.id}|${next[1]}` }] })
    + kit.note({ icon: x.state === "Ready" ? "check" : "info", tone: x.state === "Waits for a part" ? "warn" : undefined, text: `${told(x, d, own)}${own && open && d.tell.ready ? " We email you when it's ready." : ""}` })
    + kit.grid(
      `<div class="w7 pile">${kit.card({ title: "What happens with it", body: x.state === "Cancelled" ? kit.facts([["Booked", `${near(x.made)}, ${time(x.made)}`], ["Was planned for", `${near(x.at)}, ${time(x.at)}`]]) : `<ol class="steps">${steps.map((name, i) => `<li class="${i < at ? "done" : i === at ? "now" : ""}"><i>${i <= at ? kit.icon("check", 14) : ""}</i><b>${name}</b><span>${i <= at ? `${near(stepAt(x, name))}, ${time(stepAt(x, name))}` : name === "In work" ? `Planned for ${kit.soft(near(x.at))}, ${time(x.at)}` : ""}</span></li>`).join("")}</ol>` })}</div>`,
      `<div class="w5 pile">${own ? kit.card({ title: "Where to go", body: kit.facts([["Workshop", esc(PLACE.name)], ["Open", esc(openText(d.hours))], ["Phone", call(PLACE.phone)]]) }) : kit.card({ body: `<a class="who" href="${kit.href(`customer/${c.id}`)}">${kit.face(c.name, "l", c.photo)}<span class="name"><b>${esc(c.name)}</b><small>${esc(c.email)}</small></span>${kit.icon("right", 18)}</a>${kit.facts([["Phone", call(c.phone)], ["Repairs so far", link(`customer/${c.id}/repairs`, number(d.repairs.filter((y) => y.customer === c).length))], ["Customer since", date(c.since)]])}` })}${kit.card({ title: "Price", body: kit.facts([[x.service.name, `<b>${money(x.price)}</b>`], ["Paid", x.paid ? "Yes, at the pick-up" : x.state === "Cancelled" ? "Nothing to pay" : "When it's picked up"]]) })}</div>`,
    );
};

const customers = (_, d) => kit.head({ title: "Customers", text: "Everyone with an account." }) + kit.table({
  id: "customers", req: "REQ-5", label: "Customers", rows: d.customers.map((c) => ({ ...c, count: d.repairs.filter((x) => x.customer.id === c.id).length })), search: ["name", "email", "phone"], find: "Search by name, email or phone", name: (c) => c.name, sort: { by: "Repairs", down: true }, to: (c) => `customer/${c.id}`,
  views: [{ title: "All" }, { title: "New in 4 weeks", of: (c) => kit.apart(c.since) > -28 }, { title: "Blocked", of: (c) => c.blocked }],
  columns: [{ title: "Customer", value: (c) => c.name, show: (c) => kit.person(c.name, c.email, c.photo) }, { title: "Phone", value: (c) => c.phone }, { title: "Repairs", right: true, value: (c) => c.count }, { title: "Since", off: true, value: (c) => +c.since, show: (c) => date(c.since) }, { title: "Status", value: (c) => String(c.blocked), show: (c) => badge(c.blocked ? "Blocked" : "Active", c.blocked ? "bad" : "good") }],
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
  return kit.head({ path: [["Customers", "customers"]], title: c.name, lead: kit.face(c.name, "", c.photo), text: `${badge(c.blocked ? "Blocked" : "Active", c.blocked ? "bad" : "good")}`, req: "REQ-5", acts: [kit.menu({ id: "customer-more", title: "More", items: () => [{ title: c.blocked ? "Unblock" : "Block", icon: "block", danger: !c.blocked, ...(c.blocked ? { do: "block" } : { open: "block" }), arg: c.id }] })] })
    + kit.tabs({ now: tab, items: [{ id: "overview", title: "Overview", to: to("overview") }, { id: "repairs", title: "Repairs", count: own.length, to: to("repairs") }] }) + (parts[tab] || parts.overview)();
}

const paid4 = (d, s) => between(d.repairs.filter((x) => x.paid && x.service === s), 28, 0);
const services = (_, d) => kit.head({ title: "Prices", text: "What people can book. A new price counts for new bookings only.", acts: [{ title: "New service", icon: "plus", look: "main", open: "service" }] })
  + kit.offers(d.services.filter((s) => s.on).map((s) => ({
    title: s.name, star: s.star, price: money(s.price), per: `about ${s.minutes} minutes`, text: s.about, req: "REQ-8", facts: [["Repairs in 4 weeks", number(paid4(d, s).length)], ["Taken in 4 weeks", money(sum(paid4(d, s)))]],
    menu: kit.menu({ id: `service-${s.id}`, label: `More for ${s.name}`, items: () => [{ title: "Edit", icon: "edit", open: "service", arg: s.id }, { title: s.star ? "Don't recommend any more" : "Recommend this", icon: "star", do: "recommend", arg: s.star ? "" : s.id }, "-", { title: "Take off the list", icon: "archive", danger: true, do: "withdraw", arg: s.id }] }),
    act: { title: "Edit", icon: "edit", open: "service", arg: s.id },
  })))
  + (d.services.some((s) => !s.on) ? kit.card({ title: "Off the list", text: "Nobody can book these.", body: kit.rows(d.services.filter((s) => !s.on).map((s) => ({ title: s.name, text: money(s.price), control: button({ title: "Put back", small: true, do: "putBack", arg: s.id }) }))) }) : "");

/* The opening days, with what each one means for the bookings that are there already. */
const workshop = (_, d) => {
  const free = nextDays(d).find((x) => !x.off), lost = d.repairs.filter(onClosedDay(d)).length;
  return kit.head({ title: "Opening days", text: "People can book only on the days that are open.", req: "REQ-9" }) + kit.grid(
    kit.card({ size: "w7", title: "The week", text: "A change counts at once, for every new booking.", body: kit.rows(Object.entries(d.hours).map(([name, on]) => ({ title: name, text: `${on ? `08:00 to ${PLACE.until}:00` : "Closed"}${bookedOn(d, name) ? `, ${some(bookedOn(d, name), "repair", "repairs")} booked` : ""}`, control: kit.toggle({ on, label: name, do: "openOn", arg: name }) }))) }),
    `<div class="w5 pile">${kit.card({ title: "What customers see", body: kit.facts([["On the website", esc(openText(d.hours))], ["Next day to book", free ? `${free.title} ${free.text}` : "None"], ["Booked on a closed day", lost ? link("repairs/On a closed day", some(lost, "repair", "repairs")) : "None"]]) })}</div>`,
  );
};
/* Everything the owner was told, and the owner's own profile. Both are built like the customer's. */
const allNews = (_, d) => newsList("news", d.ownerNews, "What your customers did.", "ownerNews", { filters: [{ title: "About", of: (n) => (n.tone === "warn" ? "Cancelled repairs" : "New bookings"), options: ["New bookings", "Cancelled repairs"] }] });
const ownerProfile = (_, d) => kit.head({ title: "Your profile", text: "Owner of Harbour Bikes." }) + kit.grid(
  `<div class="w7 pile">${kit.card({ title: "About you", body: profile("owner-me", d.owner, "ownerPhoto", "Only you see your photo and your name.", false) })}</div>`,
  `<div class="w5 pile">${access("owner", d)}</div>`,
);
