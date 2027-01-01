/* Who uses it, all pages, what lies over a page, and what the buttons do. */
const whole = (v) => (/^\d+$/.test(v) && Number(v) > 0 ? "" : "Use a whole number above 0.");
const long = (v) => (v.length < 12 ? `At least 12 characters. This has ${v.length}.` : "");
const ANOTHER = "Another bike";
/* Whether the email about a bike that is ready goes out: the customer can switch it off in their profile. */
const mailed = (x) => x.customer !== kit.data.me || kit.data.tell.ready;
/* A step for several repairs at once. Only those change for which it is the next step. The email about a ready bike goes out a minute later, so that "Undo" takes it back too. */
const several = (ids, from, to, word) => {
  const chosen = ids.split(",").map(repair), list = chosen.filter((x) => x.state === from), left = chosen.length - list.length, mails = to === "Ready" ? list.filter(mailed).length : 0;
  kit.ui.tables.repairs?.picked.clear();
  if (!list.length) { kit.toast(`Nothing changed. None of them is ${from.toLowerCase()}`); return; }
  list.forEach((x) => { x.state = to; });
  const mail = !mails ? "" : list.length > 1 ? `. ${some(mails, "customer gets", "customers get")} an email in a minute` : ". The customer gets an email in a minute";
  kit.toast(`${list.length > 1 ? `${list.length} bikes are` : `${list[0].number} is`} ${word}${mail}${left ? `. ${some(left, "other stays as it is", "others stay as they are")}` : ""}`, { undo: () => list.forEach((x) => { x.state = from; }) });
};
/* What a visitor chose on the website stays in sight until they are signed in. */
const wanted = (then = "") => { const s = kit.data.services.find((x) => x.id === kit.data.want && x.on); return s ? `${s.name}, ${money(s.price)}. ${then}`.trim() : ""; };
const SITE = ["Back to the website", "home"];
/* The panel in which a customer books. Days and times are small tiles, so that the price stays in sight. Only customers book: the requirements give it to nobody else. */
function bookPanel(id, want) {
  const d = kit.data, days = nextDays(d), first = days.find((x) => !x.off), work = d.services.filter((s) => s.on), title = "Book a repair";
  if (!first || !work.length) return { panel: true, title, body: kit.empty({ icon: "calendar", title: "Nothing can be booked at the moment", text: `Please call us: ${PLACE.phone}.` }), acts: [{ title: "Close", kit: "hide" }] };
  const bikes = [...new Set(d.repairs.filter((x) => x.customer === d.me).map((x) => x.bike))].slice(0, 4);
  const service = (v) => work.find((s) => s.id === v.service), day = (v) => days.find((x) => x.id === v.day), clock = (v) => times(v.day).find((x) => x.id === v.time);
  return { panel: true, title, form: id, save: "Book it", req: "REQ-1", body: kit.form({
    id, values: { service: work.some((s) => s.id === want) ? want : work[0].id, day: first.id, time: times(first.id).find((x) => !x.off).id, bike: bikes[0] || ANOTHER }, fields: [
      ...(bikes.length ? [{ name: "bike", title: "Bike", type: "select", options: [...bikes, ANOTHER] }] : []), { name: "other", title: "Which bike", like: "Such as “City bike, blue”", when: (v) => v.bike === ANOTHER },
      { name: "service", title: "Work", type: "select", options: work.map((s) => [s.id, `${s.name}, ${money(s.price)}`]), hint: "Parts are extra, and only after your yes." },
      { name: "day", title: "Day", type: "chips", options: days.map((x) => [x.id, x.title, x.text, x.off]), hint: days.some((x) => x.off) ? "A day that is crossed out is full." : "" },
      { name: "time", title: "Time", type: "chips", options: (v) => times(v.day).map((x) => [x.id, x.title, "", x.off]), check: (v, all) => (clock(all).off ? `${clock(all).title} is taken on this day. Choose another time.` : "") },
    ],
    after: (v) => kit.facts([["Day and time", `${day(v).title} ${day(v).text}, ${clock(v).title}${clock(v).off ? " (taken)" : ""}`], ["To pay at the pick-up", `<b>${money(service(v).price)}</b> for ${esc(service(v).name.toLowerCase())}`]]),
    save: (v) => {
      const s = service(v), n = d.next++, at = new Date(day(v).at), customer = d.me, bike = v.bike === ANOTHER ? v.other : v.bike;
      at.setHours(Number(v.time), 0, 0, 0);
      d.repairs.unshift({ id: `r${n}`, number: `R-${n}`, at, made: new Date(), customer, bike, service: s, price: s.price, state: "Booked", paid: false });
      // The owner is told what a customer did.
      d.ownerNews.unshift({ id: `br${n}`, title: `${customer.name} booked a repair`, text: `${bike}, ${s.name}`, icon: "calendar", at: new Date(), seen: false, to: `repair/r${n}` });
      d.want = "";
      kit.toast(`R-${n} is booked for ${day(v).title} ${day(v).text} at ${clock(v).title}`);
    },
  }) };
}

const newPassword = (id, back) => ({ title: "Get a new password", text: "We send a link to your email. It works for 30 minutes.", body: kit.form({ id, fields: [{ name: "mail", title: "Email", type: "email" }], after: () => button({ title: "Send the link", look: "main", wide: true, form: id }) + button({ title: "Back to sign in", wide: true, look: "quiet", to: back }), save: () => { kit.toast("The link is on its way"); kit.go(back); } }) });
const markSeen = (list, ids) => list.forEach((n) => { if (ids.includes(n.id)) n.seen = true; });

kit.app({
  name: "Harbour Bikes", mark: kit.icon("again", 19), language: "en-GB", currency: "EUR", colour: "#0f766e", data: makeData, start: "home",
  who: {
    visitor: { title: "Visitor", role: "Visitor", name: "Visitor", site: true, home: "home", menu: [{ items: [{ page: "home", icon: "home", title: "Home" }, { page: "prices", icon: "ticket", title: "Prices" }] }], acts: () => [{ title: "Sign in", look: "main", to: "sign-in" }], foot: () => `<span>${esc(PLACE.name)}</span><span>${esc(openText(kit.data.hours))}</span><span>${call(PLACE.phone)}</span>` },
    customer: {
      title: "Customer", role: "Customer", get name() { return kit.data.me.name; }, photo: () => kit.data.me.photo, line: "Customer", email: "greta.haas@example.com", door: "sign-in", home: "mine",
      menu: [{ items: [{ page: "mine", icon: "list", title: "My repairs", phone: "Repairs" }, { page: "my-news", icon: "bell", title: "Notifications", phone: "News", count: () => kit.data.news.filter((n) => !n.seen).length }, { page: "my-settings", icon: "person", title: "Your profile", phone: "Profile" }] }],
      news: () => kit.data.news, saw: (ids) => markSeen(kit.data.news, ids), newsPage: "my-news", account: () => [{ title: "Your profile", icon: "person", to: "my-settings" }],
    },
    owner: {
      title: "Workshop owner", role: "Workshop owner", get name() { return kit.data.owner.name; }, photo: () => kit.data.owner.photo, line: "Owner", email: "jonas@example.com", door: "owner-sign-in", home: "overview", place: "Workshop", dark: true, asks: "Search repairs and customers",
      menu: [{ items: [{ page: "overview", icon: "chart", title: "Overview", phone: true }, { page: "repairs", icon: "list", title: "Repairs", phone: true, count: () => kit.data.repairs.filter((x) => x.state === "In work").length }, { page: "customers", icon: "people", title: "Customers", phone: true }] }, { title: "Workshop", items: [{ page: "services", icon: "ticket", title: "Prices", phone: true }, { page: "workshop", icon: "calendar", title: "Opening days" }] }],
      news: () => kit.data.ownerNews, saw: (ids) => markSeen(kit.data.ownerNews, ids), newsPage: "news", account: () => [{ title: "Your profile", icon: "person", to: "profile" }],
      find: (text) => [...kit.data.repairs.filter((x) => `${x.number} ${x.bike}`.toLowerCase().includes(text)).slice(0, 4).map((x) => ({ title: `${x.number}, ${x.bike}`, text: x.customer.name, icon: "list", to: `repair/${x.id}` })), ...kit.data.customers.filter((c) => c.name.toLowerCase().includes(text)).slice(0, 4).map((c) => ({ title: c.name, text: c.email, icon: "person", to: `customer/${c.id}` }))],
    },
  },
  pages: {
    home: { title: "Home", who: "visitor", standard: true, view: home }, prices: { title: "Prices", who: "visitor", view: prices },
    "sign-in": { title: "Sign in", who: "customer", door: true, req: "REQ-2", view: () => kit.door({ title: wanted() ? "Sign in to book" : "Welcome back", text: wanted("Sign in, or create an account if you are new. Then you choose your day.") || "Sign in to see your repairs.", back: SITE, promise: "Your bike is in good hands", more: "See what happens to it, and when you can pick it up.", body: kit.signIn({ who: "customer", links: [["Forgot password?", "forgot"], ["Create an account", "sign-up"]], note: "You stay signed in for 30 days." }) }) },
    forgot: { title: "Forgot password", who: "customer", door: true, req: "REQ-2", view: () => kit.door({ promise: "Your bike is in good hands", back: SITE, ...newPassword("forgot", "sign-in") }) },
    "sign-up": { title: "Create an account", who: "customer", door: true, req: "REQ-2", view: () => kit.door({ title: "Create an account", text: wanted("Then you choose your day."), back: SITE, promise: "Your bike is in good hands", body: kit.form({ id: "up", fields: [{ name: "name", title: "Name" }, { name: "mail", title: "Email", type: "email" }, { name: "pass", title: "Password", type: "password", hint: "At least 12 characters", check: long }], after: () => button({ title: "Create account", look: "main", wide: true, form: "up" }) + button({ title: "I have an account", wide: true, look: "quiet", to: "sign-in" }), save: () => { kit.enter("customer"); } }) }) },
    mine: { title: "My repairs", who: "customer", view: mine }, "mine-none": { title: "My repairs: nothing yet", of: "mine", prepare: (d) => { d.repairs = d.repairs.filter((x) => x.customer !== d.me); d.news = []; } }, "mine-full": { title: "My repairs: fully booked", of: "mine", prepare: (d) => { d.full = true; } }, "sign-in-chosen": { title: "Sign in: a repair is chosen", of: "sign-in", prepare: (d) => { d.want = d.services.find((s) => s.on).id; } },
    "mine-booking": { title: "My repairs: booking one", of: "mine", opens: ["book"] }, "my-repair": { title: "One repair", who: "customer", under: "mine", view: oneRepair(true) }, "my-settings": { title: "Your profile", who: "customer", standard: true, view: mySettings }, "my-news": { title: "Notifications", who: "customer", standard: true, view: myNews },
    "owner-sign-in": { title: "Sign in", who: "owner", door: true, req: "REQ-2", view: () => kit.door({ dark: true, place: "Workshop", title: "Sign in to the workshop", text: "For the owner of Harbour Bikes.", promise: "Repairs, customers and money at a glance", body: kit.signIn({ who: "owner", links: [["Forgot password?", "owner-forgot"], ["Customer sign-in", "sign-in"]] }) }) },
    "owner-forgot": { title: "Forgot password", who: "owner", door: true, req: "REQ-2", view: () => kit.door({ dark: true, place: "Workshop", promise: "Repairs, customers and money at a glance", ...newPassword("owner-forgot", "owner-sign-in") }) },
    overview: { title: "Overview", who: "owner", view: overview }, repairs: { title: "Repairs", who: "owner", view: repairs }, repair: { title: "One repair", who: "owner", under: "repairs", view: oneRepair(false) }, customers: { title: "Customers", who: "owner", view: customers },
    customer: { title: "One customer", who: "owner", under: "customers", view: customer }, "customer-repairs": { title: "One customer: repairs", of: "customer", args: ["c1", "repairs"] }, services: { title: "Prices", who: "owner", view: services }, workshop: { title: "Opening days", who: "owner", view: workshop },
    news: { title: "Notifications", who: "owner", standard: true, view: allNews }, profile: { title: "Your profile", who: "owner", standard: true, view: ownerProfile },
  },
  over: {
    block: (id) => { const c = kit.data.customers.find((x) => x.id === id), n = kit.data.repairs.filter((x) => x.customer === c && x.state === "Booked").length; return { title: `Block ${c.name}?`, body: kit.says(["They can't book new repairs.", n ? `${n} booked ${n === 1 ? "repair stays" : "repairs stay"} as planned.` : "Nothing is booked at the moment."]), acts: [{ title: "Don't block", kit: "hide" }, { title: "Block", look: "danger", do: "block", arg: id }] }; },
    book: (want) => bookPanel("book", want),
    // One question for both, each in their own words: the customer cancels their own repair, the owner somebody else's.
    cancel: (arg) => { const [id, owner] = arg.split("|"), x = repair(id); return { title: `Cancel ${x.number}?`, text: `${x.bike}, ${near(x.at)}`, body: kit.says(owner ? ["The time is free for other customers.", `${x.customer.name} gets no message about it. Call them if they don't know yet.`] : ["The time is free for somebody else.", "It costs nothing. You can book again at any time."]), acts: [{ title: "Keep it", kit: "hide" }, { title: "Cancel the repair", look: "danger", do: "cancel", arg: id }] }; },
    service: (id) => { const s = kit.data.services.find((x) => x.id === id); return { panel: true, title: s ? `Edit ${s.name}` : "New service", form: "service", save: s ? "Save" : "Add", req: "REQ-8", body: kit.form({ id: "service", values: s ? { name: s.name, price: String(s.price), minutes: String(s.minutes), about: s.about } : {}, fields: [{ name: "name", title: "Name" }, [{ name: "price", title: "Price", before: "€", check: whole }, { name: "minutes", title: "Minutes", check: whole }], { name: "about", title: "What is done", type: "long", free: true }], save: (v) => { const made = { name: v.name, price: Number(v.price), minutes: Number(v.minutes), about: v.about }; if (s) Object.assign(s, made); else kit.data.services.push({ id: `s${kit.data.services.length + 1}`, star: false, on: true, ...made }); kit.toast(`${v.name} is saved`); } }) }; },
    password: (who) => ({ title: "Change password", form: "password", save: "Change password", body: kit.form({ id: "password", fields: [{ name: "old", title: "Current password", type: "password" }, { name: "next", title: "New password", type: "password", hint: "At least 12 characters", check: long }], save: () => { kit.data.sign[who].changed = new Date(); kit.toast("Your password is changed"); } }) }),
    device: (arg) => { const [who, id] = arg.split("|"), x = kit.data.sign[who].devices.find((y) => y.id === id); return { title: `Sign out on ${x.title}?`, body: kit.says(["Whoever uses it there has to sign in again.", "You stay signed in on this device."]), acts: [{ title: "Stay signed in", kit: "hide" }, { title: "Sign out there", look: "danger", do: "signOutThere", arg }] }; },
  },
  tries: [{ who: "customer", title: "every day is taken", to: "mine-full" }, { who: "customer", title: "there is no repair yet", to: "mine-none" }],
  paths: [
    { title: "Book a repair", start: "sign-in", steps: ["click: Sign in", "click: Book a repair", "choose: Bike = Another bike", "type: Which bike = Racing bike", "click: Book it", "see: is booked"] },
    { title: "Finish a repair", start: "owner-sign-in", steps: ["click: Sign in", "click: Repairs", "click: Today", "see: Today"] },
  ],
  does: {
    myPhoto: (picture) => { kit.data.me.photo = picture; kit.toast(picture ? "Your new photo is saved" : "Your photo is removed"); }, ownerPhoto: (picture) => { kit.data.owner.photo = picture; kit.toast(picture ? "Your new photo is saved" : "Your photo is removed"); },
    seenAll: (list) => { markSeen(kit.data[list], kit.data[list].map((n) => n.id)); kit.toast("All are marked as read"); },
    signOutThere: (arg) => { const [who, id] = arg.split("|"), list = kit.data.sign[who].devices, x = list.find((y) => y.id === id); list.splice(list.indexOf(x), 1); kit.ui.over = null; kit.toast(`${x.title} is signed out`); },
    want: (id) => { kit.data.want = id; kit.go("sign-in"); },
    move: (arg) => { const [id, to] = arg.split("|"), x = repair(id), was = { state: x.state, paid: x.paid }; x.state = to; x.paid = to === "Picked up"; kit.toast(`${x.number}: ${to}${to === "Ready" && mailed(x) ? ". The customer gets an email in a minute" : ""}`, { undo: () => Object.assign(x, was) }); },
    putBack: (id) => { const s = kit.data.services.find((x) => x.id === id); s.on = true; kit.toast(`${s.name} is on the list again`); },
    begin: (ids) => several(ids, "Booked", "In work", "in work"),
    ready: (ids) => several(ids, "In work", "Ready", "ready"),
    cancel: (id) => { const x = repair(id), was = x.state; x.state = "Cancelled"; kit.ui.over = null; kit.toast(`${x.number} is cancelled`, { undo: () => { x.state = was; } }); },
    block: (id) => { const c = kit.data.customers.find((x) => x.id === id); c.blocked = !c.blocked; kit.ui.over = null; kit.toast(`${c.name} is ${c.blocked ? "blocked" : "active again"}`, { undo: () => { c.blocked = !c.blocked; } }); },
    recommend: (id) => { kit.data.services.forEach((s) => { s.star = s.id === id; }); kit.toast(id ? "Customers see it as recommended" : "Nothing is recommended now"); },
    withdraw: (id) => { const s = kit.data.services.find((x) => x.id === id); s.on = false; kit.toast(`${s.name} is off the list`, { undo: () => { s.on = true; } }); },
    // Closing a day changes nothing for the bikes that are booked already, and it says so.
    openOn: (name) => { const d = kit.data, n = bookedOn(d, name); d.hours[name] = !d.hours[name]; kit.toast(d.hours[name] ? `${name} is open` : `${name} is closed${n ? `. ${some(n, "booked repair stays", "booked repairs stay")} as planned` : ""}`, { undo: () => { d.hours[name] = !d.hours[name]; } }); },
    tell: (id) => { kit.data.tell[id] = !kit.data.tell[id]; kit.toast("Saved"); },
  },
});
