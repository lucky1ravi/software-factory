/* What a visitor of the website and a customer see. */
const home = (_, d) => `<section class="hero"><div><h1>Your bike repair, booked in a minute</h1><p>You see the price first, you choose a day and a time, and we email you when your bike is ready.</p><div class="k-acts">${button({ title: "Book a repair", look: "main", to: "sign-in" })}${button({ title: "See the prices", to: "prices" })}</div></div><div class="wheel" aria-hidden="true"><svg viewBox="0 0 320 210" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><g opacity=".45" stroke-width="3"><path d="M10 192h300M30 20v42M52 20v28M74 20v36M22 20h64"/></g><circle cx="86" cy="142" r="48"/><circle cx="234" cy="142" r="48"/><g stroke-width="2" opacity=".6"><path d="M86 94v96M38 142h96M52 108l68 68M120 108l-68 68M234 94v96M186 142h96M200 108l68 68M268 108l-68 68"/></g><path d="M86 142l38-68h78l-50 68H86M152 142l-32-82M234 142l-38-90h26M104 60h32"/><circle cx="152" cy="142" r="11"/></svg></div></section>`
  + kit.grid(...[["calendar", "A day and a time that suit you", "You see at once which days and times are free."], ["coin", "One clear price", "You know it before you book, and we ask before we use a part."], ["mail", "An email when it's ready", "You don't have to call and ask."]].map(([pic, title, text]) => `<div class="w4 why"><span class="k-pic main">${kit.icon(pic)}</span><div><h2>${title}</h2><p>${text}</p></div></div>`))
  + `<div class="line"><div><h2>What a repair costs</h2><p>The price of the work. Parts are extra, and only after your yes.</p></div>${button({ title: "See all prices", to: "prices" })}</div>`
  + kit.offers(d.services.filter((s) => s.on).slice(0, 3).map((s) => ({ title: s.name, star: s.star, price: money(s.price), text: s.about, act: { title: "Book this", do: "want", arg: s.id } })));
const prices = (_, d) => kit.head({ title: "Prices", text: "Parts are extra. We ask you before we use one.", req: "REQ-1" }) + kit.offers(d.services.filter((s) => s.on).map((s) => ({ title: s.name, star: s.star, price: money(s.price), per: `about ${s.minutes} minutes`, text: s.about, act: { title: "Book this", do: "want", arg: s.id } })));

function mine(_, d) {
  const own = d.repairs.filter((x) => x.customer === d.me), next = own.filter((x) => ["Booked", "In work", "Ready", "Waits for a part"].includes(x.state));
  const order = ["Ready", "Waits for a part", "In work", "Booked"], over = own.filter((x) => !next.includes(x)), chosen = d.services.find((s) => s.id === d.want && s.on), free = nextDays(d).find((x) => !x.off);
  return kit.head({ title: "My repairs", text: next.length ? `${some(next.length, "bike is", "bikes are")} with us or booked.` : "No bike is with us at the moment.", req: "REQ-3", acts: [(own.length || chosen) && { title: "Book a repair", icon: "plus", look: chosen ? "" : "main", open: "book" }] })
    + (chosen ? kit.note({ icon: "ticket", title: `${chosen.name}, ${money(chosen.price)}.`, text: "Choose a day and a time to book it.", acts: [{ title: "Choose a day", look: "main", small: true, open: "book", arg: chosen.id }] }) : "")
    + (d.full && free ? kit.note({ tone: "warn", title: "The next days are full.", text: `The next free day is ${free.title} ${free.text}.`, acts: [{ title: "Book for that day", small: true, open: "book" }] }) : "")
    + (next.length ? kit.grid(...next.sort((a, b) => order.indexOf(a.state) - order.indexOf(b.state)).map((x) => kit.card({ size: "w6", title: x.bike, text: `${x.service.name}, ${money(x.price)}`, body: `<p class="where">${state(x)} ${told(x, d)}</p>`, acts: [{ title: "Open", small: true, to: `my-repair/${x.id}` }] }))) : "")
    + (over.length ? `<div class="line"><h2>Earlier repairs</h2></div>${repairTable("mine", over, { mine: "customer", few: "One customer has only a few repairs" })}` : next.length ? "" : kit.empty({ icon: "list", title: "No repairs yet", text: "Book the first one, and you'll see here what happens with your bike.", acts: [{ title: "Book a repair", look: "main", open: "book" }] }));
}
/* A person's own profile, the same for a customer and for the owner. `sees` says who sees the photo and the name. Only a customer is called, so only a customer has a phone number. */
const profile = (id, me, does, sees, phone = true) => kit.photo({ name: me.name, photo: me.photo, do: does, text: `${sees} JPG or PNG, up to 5 MB.` }) + "<hr class=\"rule\">" + kit.form({
  id, values: { name: me.name, phone: me.phone },
  fields: [phone ? [{ name: "name", title: "Name" }, { name: "phone", title: "Phone", free: true }] : { name: "name", title: "Name" }],
  after: () => button({ title: "Save", look: "main", form: id }), save: (v) => { Object.assign(me, v); kit.toast("Your profile is saved"); return false; },
});
/* How a person signs in, and on which devices they are signed in: the same for both too. */
const access = (who, d) => kit.card({ title: "Your sign-in", body: kit.rows([
  { icon: "mail", title: "Email", text: d.sign[who].email },
  { icon: "lock", title: "Password", text: `Last changed ${kit.soft(ago(d.sign[who].changed))}`, control: button({ title: "Change password", small: true, open: "password", arg: who }) },
]) }) + kit.card({ title: "Where you are signed in", body: kit.rows(d.sign[who].devices.map((x) => ({ icon: x.icon, title: x.title, text: x.here ? "This device" : `Last used ${kit.soft(ago(x.at))}`, control: x.here ? "" : button({ title: "Sign out there", small: true, open: "device", arg: `${who}|${x.id}` }) }))) });
/* All notifications of one person: the new ones first, with search and pages. */
const newsList = (id, rows, text, list, more) => kit.head({ title: "Notifications", text, acts: [{ title: "Mark all as read", icon: "check", do: "seenAll", arg: list }] })
  + kit.table({ id, label: "Notifications", ...more, rows, search: ["title", "text"], find: "Search notifications", row: kit.newsRow, orders: [{ title: "Newest first", value: (n) => n.at, down: true }, { title: "Oldest first", value: (n) => n.at }], views: [{ title: "New", of: (n) => !n.seen, tone: "bad" }, { title: "Earlier", of: (n) => n.seen }, { title: "All", of: () => true }], empty: { icon: "bell", title: "You have seen everything", text: "What is new will be here." } });
const myNews = (_, d) => newsList("my-news", d.news, "What happened with your bikes.", "news", { few: "One customer has only a few" });
const mySettings = (_, d) => kit.head({ title: "Your profile", text: `Customer since ${date(d.me.since)}.` }) + kit.grid(
  `<div class="w7 pile">${kit.card({ title: "About you", body: profile("me", d.me, "myPhoto", "The workshop sees your photo and your name.") })}${kit.card({ title: "Messages", text: `By email, to ${d.me.email}.`, req: "REQ-6", body: kit.rows([{ icon: "mail", title: "My bike is ready", text: "We email you as soon as your bike is ready.", control: kit.toggle({ on: d.tell.ready, label: "My bike is ready", do: "tell", arg: "ready" }) }]) })}</div>`,
  `<div class="w5 pile">${access("customer", d)}</div>`,
);
