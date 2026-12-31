/* Who uses it, all pages, what lies over a page, and what the buttons do. */
const whole = (v) => (/^\d+$/.test(v) && Number(v) > 0 ? "" : "Use a whole number above 0.");
const ANOTHER = "Another bike";
function bookForm(id, forOwner, want) {
  const d = kit.data, days = nextDays(d), first = days.find((x) => !x.off), bikes = forOwner ? [] : [...new Set(d.repairs.filter((x) => x.customer === d.me).map((x) => x.bike))].slice(0, 4);
  const service = (v) => d.services.find((s) => s.id === v.service), day = (v) => days.find((x) => x.id === v.day), clock = (v) => times(v.day).find((x) => x.id === v.time);
  return kit.form({
    id, values: { service: want || "s1", day: first.id, time: times(first.id).find((x) => !x.off).id, bike: bikes[0] || ANOTHER }, fields: [
      ...(forOwner ? [{ name: "who", title: "Customer", type: "select", options: ["", ...d.customers.map((c) => c.name).sort()] }] : []),
      ...(bikes.length ? [{ name: "bike", title: "Bike", type: "select", options: [...bikes, ANOTHER] }] : []), { name: "other", title: "Which bike", like: "Such as “City bike, blue”", when: (v) => v.bike === ANOTHER },
      { name: "service", title: "Work", type: "options", options: d.services.filter((s) => s.on).map((s) => [s.id, s.name, `${money(s.price)}, ${s.minutes} minutes`]) },
      { name: "day", title: "Day", type: "options", options: days.map((x) => [x.id, x.title, x.text, x.off]) },
      { name: "time", title: "Time", type: "options", options: (v) => times(v.day).map((x) => [x.id, x.title, x.off ? "Taken" : "Free", x.off]), check: (v, all) => (clock(all).off ? `${clock(all).title} is taken on this day. Choose another time.` : "") },
    ],
    after: (v) => kit.facts([["Work", esc(service(v).name)], ["Day and time", `${day(v).title}, ${clock(v).title}${clock(v).off ? " (taken)" : ""}`], ["To pay when you pick it up", `<b>${money(service(v).price)}</b>`], ["Parts", "Extra, only after your yes"]]),
    save: (v) => {
      const s = service(v), n = 2001 + d.repairs.length - 934, at = new Date(day(v).at);
      at.setHours(Number(v.time), 0, 0, 0);
      d.repairs.unshift({ id: `r${n}`, number: `R-${n}`, at, made: new Date(), customer: d.customers.find((c) => c.name === v.who) || d.me, bike: v.bike === ANOTHER ? v.other : v.bike, service: s, extra: 0, price: s.price, state: "Booked", paid: false });
      d.want = "";
      kit.toast(`R-${n} is booked for ${day(v).title} at ${clock(v).title}`);
    },
  });
}

const newPassword = (id, back) => ({ title: "Get a new password", text: "We send a link to your email. It works for 30 minutes.", body: kit.form({ id, fields: [{ name: "mail", title: "Email", type: "email" }], after: () => button({ title: "Send the link", look: "main", wide: true, form: id }) + button({ title: "Back to sign in", wide: true, look: "quiet", to: back }), save: () => { kit.toast("The link is on its way"); kit.go(back); } }) });
const markSeen = (list, ids) => list.forEach((n) => { if (ids.includes(n.id)) n.seen = true; });

kit.app({
  name: "Harbour Bikes", mark: kit.icon("again", 19), language: "en-GB", currency: "EUR", colour: "#0f766e", data: makeData, start: "home",
  who: {
    visitor: { title: "Visitor", role: "Visitor", name: "Visitor", site: true, home: "home", menu: [{ items: [{ page: "home", icon: "home", title: "Home" }, { page: "prices", icon: "ticket", title: "Prices" }] }], acts: () => [{ title: "Sign in", look: "main", to: "sign-in" }], foot: () => "<span>Harbour Bikes, Quay 4</span><span>Monday to Friday, 08:00 to 18:00</span>" },
    customer: {
      title: "Customer", role: "Customer", get name() { return kit.data.me.name; }, photo: () => kit.data.me.photo, line: "Customer", email: "greta.haas@example.com", door: "sign-in", home: "mine",
      menu: [{ items: [{ page: "mine", icon: "list", title: "My repairs", phone: "Repairs" }, { page: "my-news", icon: "bell", title: "Notifications", phone: "News", count: () => kit.data.news.filter((n) => !n.seen).length }, { page: "my-settings", icon: "person", title: "Your profile", phone: "Profile" }] }],
      news: () => kit.data.news, saw: (ids) => markSeen(kit.data.news, ids), newsPage: "my-news", account: () => [{ title: "Your profile", icon: "person", to: "my-settings" }],
    },
    owner: {
      title: "Workshop owner", role: "Workshop owner", get name() { return kit.data.owner.name; }, photo: () => kit.data.owner.photo, line: "Owner", email: "jonas@example.com", door: "owner-sign-in", home: "overview", place: "Workshop", dark: true, asks: "Search repairs and customers",
      menu: [{ items: [{ page: "overview", icon: "chart", title: "Overview", phone: true }, { page: "repairs", icon: "list", title: "Repairs", phone: true, count: () => kit.data.repairs.filter((x) => x.state === "In work").length }, { page: "customers", icon: "people", title: "Customers", phone: true }] }, { title: "Workshop", items: [{ page: "services", icon: "ticket", title: "Prices", phone: true }, { page: "workshop", icon: "sliders", title: "Settings" }] }],
      news: () => kit.data.ownerNews, saw: (ids) => markSeen(kit.data.ownerNews, ids), account: () => [{ title: "Your profile", icon: "person", to: "workshop/account" }],
      find: (text) => [...kit.data.repairs.filter((x) => `${x.number} ${x.bike}`.toLowerCase().includes(text)).slice(0, 4).map((x) => ({ title: `${x.number}, ${x.bike}`, text: x.customer.name, icon: "list", to: `repair/${x.id}` })), ...kit.data.customers.filter((c) => c.name.toLowerCase().includes(text)).slice(0, 4).map((c) => ({ title: c.name, text: c.email, icon: "person", to: `customer/${c.id}` }))],
    },
  },
  pages: {
    home: { title: "Home", who: "visitor", standard: true, view: home }, prices: { title: "Prices", who: "visitor", view: prices },
    "sign-in": { title: "Sign in", who: "customer", door: true, req: "REQ-2", view: () => kit.door({ title: "Welcome back", text: "Sign in to see your repairs.", promise: "Your bike is in good hands", more: "See what happens to it, and when you can pick it up.", body: kit.signIn({ who: "customer", links: [["Forgot password?", "forgot"], ["Create an account", "sign-up"]], note: "You stay signed in for 30 days." }) }) },
    forgot: { title: "Forgot password", who: "customer", door: true, req: "REQ-2", view: () => kit.door({ promise: "Your bike is in good hands", ...newPassword("forgot", "sign-in") }) },
    "sign-up": { title: "Create an account", who: "customer", door: true, req: "REQ-2", view: () => kit.door({ title: "Create an account", promise: "Your bike is in good hands", body: kit.form({ id: "up", fields: [{ name: "name", title: "Name" }, { name: "mail", title: "Email", type: "email" }, { name: "pass", title: "Password", type: "password", hint: "At least 12 characters", check: (v) => (v.length < 12 ? `At least 12 characters. This has ${v.length}.` : "") }], after: () => button({ title: "Create account", look: "main", wide: true, form: "up" }) + button({ title: "I have an account", wide: true, look: "quiet", to: "sign-in" }), save: () => { kit.enter("customer"); } }) }) },
    mine: { title: "My repairs", who: "customer", view: mine }, "mine-none": { title: "My repairs: nothing yet", of: "mine", prepare: (d) => { d.repairs = d.repairs.filter((x) => x.customer !== d.me); } }, "mine-full": { title: "My repairs: fully booked", of: "mine", prepare: (d) => { d.full = true; } },
    "mine-booking": { title: "My repairs: booking one", of: "mine", opens: ["book"] }, "my-repair": { title: "One repair", who: "customer", under: "mine", view: oneRepair(true) }, "my-settings": { title: "Your profile", who: "customer", standard: true, view: mySettings }, "my-news": { title: "Notifications", who: "customer", standard: true, view: myNews },
    "owner-sign-in": { title: "Sign in", who: "owner", door: true, req: "REQ-2", view: () => kit.door({ dark: true, place: "Workshop", title: "Sign in to the workshop", text: "For the owner of Harbour Bikes.", promise: "Repairs, customers and money at a glance", body: kit.signIn({ who: "owner", links: [["Forgot password?", "owner-forgot"], ["Are you a customer? Sign in here", "sign-in"]] }) }) },
    "owner-forgot": { title: "Forgot password", who: "owner", door: true, req: "REQ-2", view: () => kit.door({ dark: true, place: "Workshop", promise: "Repairs, customers and money at a glance", ...newPassword("owner-forgot", "owner-sign-in") }) },
    overview: { title: "Overview", who: "owner", view: overview }, repairs: { title: "Repairs", who: "owner", view: repairs }, repair: { title: "One repair", who: "owner", under: "repairs", view: oneRepair(false) }, customers: { title: "Customers", who: "owner", view: customers },
    customer: { title: "One customer", who: "owner", under: "customers", view: customer }, "customer-repairs": { title: "One customer: repairs", of: "customer", args: ["c1", "repairs"] }, services: { title: "Prices", who: "owner", view: services }, workshop: { title: "Settings", who: "owner", view: workshop }, "owner-profile": { title: "Settings: your profile", of: "workshop", args: ["account"] },
  },
  over: {
    block: (id) => { const c = kit.data.customers.find((x) => x.id === id), n = kit.data.repairs.filter((x) => x.customer === c && x.state === "Booked").length; return { title: `Block ${c.name}?`, body: kit.says(["They can't book new repairs.", n ? `${n} booked ${n === 1 ? "repair stays" : "repairs stay"} as planned.` : "Nothing is booked at the moment."]), acts: [{ title: "Don't block", kit: "hide" }, { title: "Block", look: "danger", do: "block", arg: id }] }; },
    book: (want) => ({ panel: true, title: "Book a repair", form: "book", save: "Book it", req: "REQ-1", body: bookForm("book", false, want) }), repair: () => ({ panel: true, title: "New repair", text: "For a customer who called or came in.", form: "new-repair", save: "Book it", req: "REQ-1", body: bookForm("new-repair", true) }),
    cancel: (id) => ({ title: `Cancel ${repair(id).number}?`, text: `${repair(id).bike}, ${near(repair(id).at)}`, body: kit.says(["The time is free for somebody else.", "It costs nothing. You can book again at any time."]), acts: [{ title: "Keep it", kit: "hide" }, { title: "Cancel the repair", look: "danger", do: "cancel", arg: id }] }),
    service: (id) => { const s = kit.data.services.find((x) => x.id === id); return { panel: true, title: s ? `Edit ${s.name}` : "New service", form: "service", save: s ? "Save" : "Add", req: "REQ-8", body: kit.form({ id: "service", values: s ? { name: s.name, price: String(s.price), minutes: String(s.minutes), about: s.about } : {}, fields: [{ name: "name", title: "Name" }, [{ name: "price", title: "Price", before: "€", check: whole }, { name: "minutes", title: "Minutes", check: whole }], { name: "about", title: "What is done", type: "long", free: true }], save: (v) => { const made = { name: v.name, price: Number(v.price), minutes: Number(v.minutes), about: v.about }; if (s) Object.assign(s, made); else kit.data.services.push({ id: `s${kit.data.services.length + 1}`, star: false, on: true, ...made }); kit.toast(`${v.name} is saved`); } }) }; },
  },
  tries: [{ who: "customer", title: "every day is taken", to: "mine-full" }, { who: "customer", title: "there is no repair yet", to: "mine-none" }],
  paths: [
    { title: "Book a repair", start: "sign-in", steps: ["click: Sign in", "click: Book a repair", "choose: Bike = Another bike", "type: Which bike = Racing bike", "click: Book it", "see: is booked"] },
    { title: "Finish a repair", start: "owner-sign-in", steps: ["click: Sign in", "click: Repairs", "click: Today", "see: Today"] },
  ],
  does: {
    myPhoto: (picture) => { kit.data.me.photo = picture; kit.toast(picture ? "Your new photo is saved" : "Your photo is removed"); }, ownerPhoto: (picture) => { kit.data.owner.photo = picture; kit.toast(picture ? "Your new photo is saved" : "Your photo is removed"); },
    seenAll: () => { markSeen(kit.data.news, kit.data.news.map((n) => n.id)); kit.toast("All are marked as read"); },
    want: (id) => { kit.data.want = id; kit.go("sign-in"); },
    move: (arg) => { const [id, to] = arg.split("|"), x = repair(id), was = { state: x.state, paid: x.paid }; x.state = to; x.paid = to === "Picked up"; kit.toast(`${x.number}: ${to}${to === "Ready" ? ". The customer gets a message" : ""}`, { undo: () => Object.assign(x, was) }); },
    putBack: (id) => { const s = kit.data.services.find((x) => x.id === id); s.on = true; kit.toast(`${s.name} is on the list again`); },
    ready: (ids) => { const list = ids.split(",").map(repair), was = list.map((x) => x.state); list.forEach((x) => { x.state = "Ready"; }); kit.ui.tables.repairs?.picked.clear(); kit.toast(list.length > 1 ? `${list.length} bikes are ready` : `${list[0].number} is ready. The customer gets a message`, { undo: () => list.forEach((x, i) => { x.state = was[i]; }) }); },
    cancel: (id) => { const x = repair(id), was = x.state; x.state = "Cancelled"; kit.ui.over = null; kit.toast(`${x.number} is cancelled`, { undo: () => { x.state = was; } }); },
    block: (id) => { const c = kit.data.customers.find((x) => x.id === id); c.blocked = !c.blocked; kit.ui.over = null; kit.toast(`${c.name} is ${c.blocked ? "blocked" : "active again"}`, { undo: () => { c.blocked = !c.blocked; } }); },
    recommend: (id) => { kit.data.services.forEach((s) => { s.star = s.id === id; }); kit.toast(id ? "Customers see it as recommended" : "Nothing is recommended now"); },
    withdraw: (id) => { const s = kit.data.services.find((x) => x.id === id); s.on = false; kit.toast(`${s.name} is off the list`, { undo: () => { s.on = true; } }); },
    openOn: (name) => { kit.data.hours[name] = !kit.data.hours[name]; kit.toast(`${name} is ${kit.data.hours[name] ? "open" : "closed"}`); }, tell: (id) => { kit.data.tell[id] = !kit.data.tell[id]; kit.toast("Saved"); },
  },
});
