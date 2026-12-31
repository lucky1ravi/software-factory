/* What the pages of both sides share: words, rules of plans, coupons, refunds, and signing in. */
const { esc, number, money, date, time, near, badge, button } = kit;
const D = () => kit.data;
const many = (n, one, more) => `${number(n)} ${n === 1 ? one : more}`;
const link = (to, text) => `<a class="k-link" href="${kit.href(to)}">${esc(text)}</a>`;
const mailHtml = (e) => esc(e).replace(/([@.])/g, "$1<wbr>");
const mailSoft = (e) => String(e).replace(/([@.])/g, "$1\u200b");
const cut = (text, n) => (text.length <= n ? text : `${text.slice(0, n).replace(/\s+\S*$/, "")}…`);
const listed = (list, and = "and") => (list.length < 2 ? list.join("") : `${list.slice(0, -1).join(", ")} ${and} ${list.at(-1)}`);
const when = (d) => `${near(d)}, ${time(d)}`;
const exact = (d) => `${date(d)}, ${time(d)}`;
const iso = (d) => (d ? `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}` : "");
const clock = (d) => (d ? `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}` : "");
const isMail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.trim());
const sameMail = (a, b) => a.trim().toLowerCase() === b.trim().toLowerCase();
const personCell = (u, email) => `<span class="k-person">${kit.face(u ? u.name : "Deleted account", "", u?.photo)}<span>${esc(u ? u.name : "Deleted account")}<small class="mail">${mailHtml(u ? u.email : email)}</small></span></span>`;
const mate = (u, extra = "") => `<li class="mate">${kit.face(u.name, "", u.photo)}<b>${esc(u.name)}</b><span class="mail">${mailHtml(u.email)}</span>${extra ? `<div class="mate-act">${extra}</div>` : ""}</li>`;
const log = (u, what, kind, self = true) => { const at = new Date(); u.history.unshift({ id: `x${at.getTime()}${u.history.length}`, at, what, kind, self }); if (self) u.lastActive = at; };

/* ---------- lists on a phone ---------- */
/* True where the page is as narrow as a phone: the kit decides the number of rows in the same way. */
const small = () => kit.ui.phone || innerWidth < 820;
const whole = (text) => `<span class="nb">${esc(text)}</span>`;
const dayTime = (d) => (Math.abs(kit.apart(d)) < 300 ? `${date(d).replace(/ \d{4}$/, "")}, ${time(d)}` : exact(d));
/* A table on a laptop, and on a phone cards of their own, without the titles of the columns.
   card(r) gives what stands at the left of the first line, at its right, and the lines below, all ready HTML. */
/* On a phone there are no titles of columns to press, so a choice "Order" has the same orders, both ways. */
function ordersOf(t) {
  if (t.short || !t.sort || !t.rows.length) return undefined;
  const words = (c) => { const v = c.value(t.rows[0]); return typeof v === "string" ? ["A to Z", "Z to A"] : Math.max(...t.rows.map((r) => c.value(r))) > 1e11 ? ["earliest first", "latest first"] : ["lowest first", "highest first"]; };
  const all = t.columns.filter((c) => !c.still).flatMap((c) => words(c).map((w, i) => ({ title: `${c.title}, ${w}`, value: c.value, down: i === 1, by: c.title }))), first = all.find((o) => o.by === t.sort.by && o.down === !!t.sort.down);
  return first ? [first, ...all.filter((o) => o !== first)] : all;
}
const listOf = (t, card) => { const html = bothOf(t, card); return t.none ? html.replace("<b>Nothing found</b>", `<b>${esc(t.none)}</b>`) : html; };
const bothOf = (t, card) => (small() ? kit.table({ ...t, orders: ordersOf(t), above: t.short ? `<h2 class="list-title">${esc(t.label)}</h2>` : undefined, row: (r) => {
  const [top, side, ...lines] = card(r), to = t.to?.(r), id = String(r.id), acts = t.acts && kit.menu({ id: `${t.id}#${id}`, label: `More for ${t.name?.(r) ?? id}`, items: () => t.acts(r) });
  const inside = `<span class="entry-top">${top}${side ? `<span class="entry-side">${side}</span>` : ""}</span>${lines.filter(Boolean).map((l) => `<span class="entry-line">${l}</span>`).join("")}`;
  return `<li class="entry ${acts ? "more" : ""}" data-key="${esc(id)}">${to ? `<a class="entry-in" href="${esc(kit.href(to))}">${inside}</a>` : t.open ? `<button type="button" class="entry-in" data-open="${t.open}" data-arg="${esc(id)}">${inside}</button>` : `<div class="entry-in">${inside}</div>`}${acts || ""}</li>`;
} }) : kit.table(t));

/* A message at the top of a page. On a phone its button has a line of its own. */
const tell = (n) => `<div class="tell ${n.tone || ""}" role="status"${n.req ? ` data-req="${n.req}"` : ""}>${kit.icon(n.icon || "warning")}<p><b>${esc(n.title)}</b> ${esc(n.text)}</p>${n.acts ? `<div class="k-acts">${kit.buttons(n.acts)}</div>` : ""}</div>`;

/* ---------- plans ---------- */
const planOf = (id) => D().plans.find((p) => p.id === id);
const planName = (u) => (u.sub ? planOf(u.sub.plan).name : "Free");
const limitsOf = (u) => u.sub?.limits || planOf("free");
const daily = (u, way) => Math.min(u.daily[way] ?? D().start[way], limitsOf(u)[way === "SMS" ? "sms" : "wa"]);
const offered = (way) => D().offered[way];
const textWays = () => ["SMS", "WhatsApp"].filter(offered);
const perDay = (p, way) => (way === "SMS" ? p.sms : p.wa);
// A way that isn't offered at the moment is named nowhere, neither to users nor on the owner's pages.
const textLimits = (p) => { const ways = textWays(); return ways.length ? `${ways.map((w) => `${number(perDay(p, w))} ${w}`).join(" and ")} ${ways.length === 1 && perDay(p, ways[0]) === 1 ? "reminder" : "reminders"} a day` : ""; };
/* A way really reaches a person only if it's offered, switched on, and part of the plan. */
const wayOn = (u, w) => offered(w) && u.ways[w] && (!textWays().includes(w) || perDay(limitsOf(u), w) > 0);
/* The kit's plans, but a line that says 0 has no green tick. */
const offersOf = (list) => kit.offers(list).replace(/<li><svg[^>]*><path[^>]*><\/svg>(0 SMS and 0 WhatsApp|0 SMS|0 WhatsApp)(?= reminders)/g, (m, what) => `<li class="not">${kit.icon("close", 16)}${what}`);
const gets = (p) => [textLimits(p), p.people ? `Share a task with up to ${many(p.people, "person", "people")}` : "No sharing", p.tasks === null ? "As many tasks as you like" : `Up to ${many(p.tasks, "task", "tasks")}`].filter(Boolean);
const subText = (u) => (!u.sub ? "No payment, no end" : { renews: `Renews on ${date(u.sub.next)}`, ends: `Ends on ${date(u.sub.next)}, then Free`, gift: `Given free until ${date(u.sub.next)}, then Free`, days: `Free until ${date(u.sub.next)}, then Free` }[u.sub.state]);
const mineOf = (d, u = d.me) => d.tasks.filter((t) => t.owner === u && !t.archived);
const ends = (u, state, price, days) => ({ plan: "", price, since: new Date(), next: days ? kit.day(days, 23, 59) : monthsOn(safeDay(new Date()), 1), state, to: null });
function startPlan(u, plan, { paid = 0, state = "renews", days = 0, code = "" } = {}) {
  const d = D();
  freeCoupon(u);
  u.sub = { ...ends(u, state, state === "renews" ? plan.price : 0, days), plan: plan.id, limits: { sms: plan.sms, wa: plan.wa, people: plan.people, tasks: plan.tasks } };
  if (paid) { d.payments.unshift({ id: `p${d.payments.length + 1}`, user: u, email: u.email, plan: plan.name, planId: plan.id, price: plan.price, amount: paid, coupon: code, at: new Date(), state: "Paid", kind: "First payment", refund: 0, refundAt: null, invoice: `TD-${String(++d.invoice).padStart(4, "0")}` }); log(u, `Paid ₹${paid} for ${plan.name}`, "Plan and payments"); }
}

/* ---------- coupons ---------- */
/* A planned move that is called off, for any reason, gives its coupon back: nothing was paid with it. */
function freeCoupon(u) {
  const to = u.sub?.to;
  if (!to?.used) return false;
  to.coupon.usedBy = to.coupon.usedBy.filter((x) => x !== to.used);
  return true;
}
const couponState = (c) => (!c.on ? "Switched off" : c.end && c.end < new Date() ? "Ended" : c.uses && c.usedBy.length >= c.uses ? "Used up" : "On");
const COUPON_TONE = { On: "good", Ended: "", "Used up": "warn", "Switched off": "" };
const couponGives = (c) => (c.kind === "percent" ? `${c.value}% off one payment` : c.kind === "amount" ? `${money(c.value)} off one payment` : `${many(c.value, "free day", "free days")} of ${planOf(c.plan).name}`);
const couponKind = (c) => ({ percent: "Percentage off", amount: "Amount off", days: "Free days" })[c.kind];
function couponProblem(code, plan, u) {
  const c = D().coupons.find((x) => x.code === code.trim().toUpperCase()), state = c && couponState(c);
  if (!c) return "We don't know this code. Check the spelling.";
  if (state === "Switched off") return "This coupon is switched off.";
  if (state === "Ended") return `This coupon ended on ${date(c.end)}.`;
  if (state === "Used up") return "This coupon is used up.";
  if (c.uses && c.usedBy.some((x) => x.user === u && x !== u.sub?.to?.used)) return "You have used this coupon already.";
  if (c.kind === "days" && c.plan !== plan.id) return `This coupon is for the plan ${planOf(c.plan).name}.`;
  if (u.sub && (c.kind === "days" || priceWith(c, plan.price) === 0)) return "This coupon works only while you are on Free.";
  return "";
}
/* What a person pays and gets, with or without a coupon. The price is shown before anyone pays. */
function quote(plan, u, code) {
  const typed = (code || "").trim().toUpperCase(), bad = typed ? couponProblem(typed, plan, u) : "", c = typed && !bad ? D().coupons.find((x) => x.code === typed) : null;
  return { c, bad, days: c?.kind === "days" ? c.value : 0, price: c ? priceWith(c, plan.price) : plan.price };
}

/* ---------- payments and refunds ---------- */
const PAY_TONE = { Paid: "good", Failed: "bad", Refunded: "", "Partly refunded": "", "To refund": "warn" };
const payState = (p) => badge(p.state, PAY_TONE[p.state]);
const backText = (p) => (p.refund ? `${money(p.refund)} back on ${date(p.refundAt).replace(/ \d{4}$/, "")}` : "");
const payTitle = (p) => p.invoice || (p.kind === "Late charge" ? "Late charge" : "Failed payment");
const payCard = (one) => (p) => { const side = `<b>${money(p.amount)}</b>${payState(p)}`, code = p.coupon ? `, ${whole(p.coupon)}` : "";
  return one ? [`<b>${esc(p.plan)}, ${esc(p.kind.toLowerCase())}</b>`, side, `${whole(date(p.at))}, ${p.invoice ? whole(p.invoice) : "no invoice"}${code}`, backText(p)] : [`<b>${esc(p.user?.name || "Deleted account")}</b>`, side, `<span class="mail">${mailHtml(p.email)}</span>`, `${esc(p.plan)}, ${esc(p.kind.toLowerCase())}, ${whole(date(p.at))}${p.invoice ? `, ${whole(p.invoice)}` : ""}${code}`, backText(p)]; };
/* A refund lowers the total of the month in which it is reported, so that a past month never changes. */
const received = (list, from, to) => list.reduce((n, p) => n + (p.state !== "Failed" && p.at >= from && p.at < to ? p.amount : 0) - (p.refundAt && p.refundAt >= from && p.refundAt < to ? p.refund : 0), 0);
const latestPaid = (d, u) => d.payments.filter((p) => p.user === u && p.state !== "Failed" && p.kind !== "Late charge").sort((a, b) => b.at - a.at)[0];
function reportRefund(p) {
  const d = D(), u = p.user, current = u && p.kind !== "Late charge" && u.sub && ["renews", "ends"].includes(u.sub.state) && latestPaid(d, u) === p;
  Object.assign(p, { state: "Refunded", refund: p.amount, refundAt: new Date() });
  if (current) { freeCoupon(u); u.sub = null; }
  if (u) log(u, `₹${p.amount} refunded`, "Plan and payments", false);
  return current ? `${u.name} is on Free now` : "No plan changes";
}
const taxOf = (p) => { const net = Math.round((p.amount / (1 + D().gst.rate / 100)) * 100) / 100; return [net, Math.round((p.amount - net) * 100) / 100]; };
const invoiceBody = (p) => { const g = D().gst, [net, tax] = taxOf(p); return `<div class="invoice"><header><div><b>${esc(g.seller)}</b><small>${esc(g.address)}</small><small>GST number ${esc(g.number)}</small></div><div class="to-right"><b>${esc(p.invoice)}</b><small>${date(p.at)}</small></div></header><p>For</p><p class="mail">${mailHtml(p.email)}</p>${kit.facts([["Plan", esc(p.plan)], ["Month", `${date(p.at)} to ${date(new Date(+monthsOn(p.at, 1) - DAY))}`], ["Tax code", esc(g.code)], p.coupon && ["Coupon used", esc(p.coupon)], ["Before GST", money(net)], [`GST ${g.rate}%`, money(tax)], ["Paid in all", `<b>₹${p.amount.toFixed(2)}</b>`], p.refund ? ["Refunded", `${money(p.refund)} on ${date(p.refundAt)}`] : null])}</div>`; };

/* ---------- deleting an account: what goes, and what stays ---------- */
function eraseUser(u) {
  const d = D();
  freeCoupon(u);
  d.tasks = d.tasks.filter((t) => t.owner !== u || t.people.length);
  for (const t of d.tasks) { if (t.owner === u) Object.assign(t, { owner: null, archived: t.archived || new Date(), remind: null }); t.people = t.people.filter((x) => x.user !== u); }
  d.tasks = d.tasks.filter((t) => t.owner || t.people.length);
  d.payments.forEach((p) => { if (p.user === u) p.user = null; });
  d.coupons.forEach((c) => c.usedBy.forEach((x) => { if (x.user === u) x.user = null; }));
  d.failed = d.failed.filter((m) => m.user !== u);
  d.ownerNews = d.ownerNews.filter((n) => n.to !== `user/${u.id}` && !n.title.includes(u.name) && !n.text.includes(u.name));
  d.users = d.users.filter((x) => x !== u);
  if (d.me === u) { d.me = d.users[0]; d.mail = ""; }
}

/* ---------- signing in ---------- */
const passOf = (u) => u.pass || "Monsoon-42";
function wrongPass(door, right) {
  const at = D().doors[door];
  if (at.until > Date.now()) return `Too many wrong passwords. Wait until ${time(new Date(at.until))}. Until then even the right password is refused.`;
  if (right) { at.wrong = 0; return ""; }
  at.wrong += 1;
  if (at.wrong >= 5) { Object.assign(at, { wrong: 0, until: Date.now() + 15 * MIN }); return `5 wrong passwords. Wait 15 minutes, until ${time(new Date(at.until))}.`; }
  return `Wrong password. After ${5 - at.wrong} more you wait 15 minutes.`;
}
function mayEnter(door, v, all) {
  const d = D();
  if (d.offline) return "No internet. You need it to sign in.";
  if (door === "admin") return wrongPass("admin", sameMail(all.mail, d.owner.email) && v === "Harbour-77");
  if (d.pending && sameMail(all.mail, d.pending.email) && v === d.pending.pass) return "Confirm your email first. Open the link that we sent you.";
  const u = d.users.find((x) => sameMail(x.email, all.mail)), wrong = wrongPass("person", u && v === passOf(u));
  return wrong || (u.blocked ? `This account is blocked. Write to ${d.contact.email}.` : "");
}
/* The sample sign-in is filled in only until somebody signs out. From then on the fields stay empty, for both kinds of user. */
let leftOnce = false;
const signedOut = () => { leftOnce = true; for (const id of ["in-person", "in-admin", "forgot-person", "forgot-admin"]) delete kit.ui.forms[id]; };
function sampleIn(door) {
  const d = D(), u = door === "person" && d.users.find((x) => x.email === d.mail);
  if (leftOnce) return { mail: "", pass: "" };
  return door === "admin" ? { mail: d.owner.email, pass: "Harbour-77" } : u && !u.pass ? { mail: u.email, pass: passOf(u) } : { mail: "", pass: "" };
}
/* From the dark bar of the prototype: fills in the sample again, for people who try it out. */
function fillSample(door) {
  const d = D(), u = d.users.find((x) => !x.pass && !x.blocked), form = kit.ui.forms[`in-${door}`];
  if (form) Object.assign(form, { values: door === "admin" ? { mail: d.owner.email, pass: "Harbour-77" } : { mail: u.email, pass: passOf(u) }, wrong: {} });
  kit.toast("The sample email and password are filled in");
}
const signForm = (door, links) => { const id = `in-${door}`, d = D(); return kit.form({ id, values: sampleIn(door),
  fields: [{ name: "mail", title: "Email", type: "email", check: (v) => (isMail(v) ? "" : "This isn't a whole email address.") }, { name: "pass", title: "Password", type: "password", check: (v, all) => (isMail(all.mail) ? mayEnter(door, v, all) : "") }],
  after: () => `${button({ title: "Sign in", look: "main", wide: true, form: id })}<div class="k-or">${links.map(([title, to]) => link(to, title)).join("")}</div><p class="k-legal"><span class="even">This device stays signed in for 30 days, or until you sign out.</span></p>`,
  save: (v) => { if (door === "person") { d.me = d.users.find((u) => sameMail(u.email, v.mail)); d.mail = d.me.email; d.doorNote = null; log(d.me, "Signed in", "Signing in"); d.me.lastIn = new Date(); } kit.enter(door); } }); };
const art = '<div class="art" aria-hidden="true"><p class="off"><i></i><span></span></p><p class="on"><i></i><span></span><em></em></p><p><i></i><span></span><em></em><em></em></p></div>';
const gate = (g) => kit.door({ promise: "Everything you have to do, on all your devices", more: "Add it, tick it off, and share it with the people who help you.", art, ...g });
/* The picture beside the super admin's sign-in: two key figures and a chart, without numbers, because nobody is signed in yet. */
const ownerArt = `<div class="glance" aria-hidden="true"><div><i></i><b></b><span></span></div><div><i></i><b></b><span></span></div><div class="bars">${[34, 48, 40, 62, 55, 74, 68, 96].map((h) => `<em style="height:${h}%"></em>`).join("")}</div></div>`;
const adminGate = (g) => kit.door({ dark: true, art: ownerArt, place: "Super admin", promise: "Users, plans and payments at a glance", more: "One account, for the person who runs the app.", ...g });
const newPass = { name: "pass", title: "New password", type: "password", hint: "At least 8 characters", check: (v) => (v.length < 8 ? `At least 8 characters. This has ${v.length}.` : "") };
const askLink = (door, back, wrap) => wrap({ title: "Forgot your password?", text: "We send you a link. It works once, for 30 minutes.", body: kit.form({ id: `forgot-${door}`, values: { mail: sampleIn(door).mail }, fields: [{ name: "mail", title: "Email", type: "email", check: (v) => (D().offline ? "No internet. Nothing was sent." : isMail(v) ? "" : "This isn't a whole email address.") }],
  after: () => button({ title: "Send the link", look: "main", wide: true, form: `forgot-${door}` }) + button({ title: "Back to sign in", look: "quiet", wide: true, to: back }), save: () => { kit.toast("If this email has an account, the link is on its way"); kit.go(back); } }) });

/* True where this device can show Hindi letters: without them, every letter is the same empty box. */
let hindi;
function hasHindi() {
  if (hindi !== undefined) return hindi;
  const c = Object.assign(document.createElement("canvas"), { width: 40, height: 40 }).getContext("2d", { willReadFrequently: true });
  const look = (letter) => { c.clearRect(0, 0, 40, 40); c.font = `26px ${getComputedStyle(document.body).fontFamily}`; c.fillText(letter, 4, 30); return c.getImageData(0, 0, 40, 40).data.join(); };
  try { hindi = look("ह") !== look("क"); } catch { hindi = true; }
  return hindi;
}

/* ---------- without internet ---------- */
const NEEDS = '<small class="needs">Needs internet</small>';
/* A button that is switched off without internet, with the reason beside it. */
const onlineOnlyHtml = (b) => (D().offline ? onlineOnly(b) : button(b));
const onlineOnly = (b) => (D().offline ? `<span class="with-need">${NEEDS}${button({ ...b, off: true })}</span>` : b);
const noNet = (what) => ({ title: "No internet", body: kit.note({ tone: "warn", title: `${what} needs internet.`, text: what === "Cancelling" && D().me.sub ? `${planName(D().me)} is not cancelled and still renews. Press again when the connection is back.` : "Nothing was changed. Try again when the connection is back." }), acts: [{ title: "Close", kit: "hide", look: "main" }] });
/* Everything that reaches the server or other people is refused without internet. */
const guarded = (map, needs) => Object.fromEntries(Object.entries(map).map(([key, f]) => [key, needs[key] ? (...a) => { if (!D().offline) return f(...a); kit.show("nonet", needs[key]); return undefined; } : f]));
const guardedOver = (map, needs) => Object.fromEntries(Object.entries(map).map(([key, f]) => [key, needs[key] ? (arg) => (D().offline ? noNet(needs[key]) : f(arg)) : f]));
const stopped = (what) => { if (!D().offline) return false; kit.toast(`No internet. ${what} was not saved, and nothing was changed.`, { icon: "warning" }); return true; };
const newsList = (id, rows, empty) => kit.table({ id, label: "Notifications", rows, few: rows.length < 60 ? "This person has been told only a few things so far" : undefined, search: ["title", (n) => n.text.replaceAll("\u200b", "")], find: "Search notifications", row: kit.newsRow, orders: [{ title: "Newest first", value: (n) => +n.at, down: true }, { title: "Oldest first", value: (n) => +n.at }],
  filters: [{ title: "About", of: (n) => n.about || ({ coin: "Payments", warning: "Payments", addPerson: "New users", message: "Failed messages" }[n.icon] || "Other") }],
  views: [{ title: "New", of: (n) => !n.seen, tone: "bad" }, { title: "Earlier", of: (n) => n.seen }, { title: "All", of: () => true }], empty: { icon: "bell", title: "Nothing new", text: empty } });
const markSeen = (list, ids) => list.forEach((n) => { if (ids.includes(n.id)) n.seen = true; });
