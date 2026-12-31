/* Made-up data: the same every time, and as much as the app holds after a bit more than a year. */
const MIN = 60000, HOUR = 3600000, DAY = 86400000;
const WAYS = ["Notification", "Email", "SMS", "WhatsApp"];
const MODES = ["View only", "Update", "Edit"];
const FIRST = "Aarav Aditi Ajay Akash Amit Ananya Anil Anita Arjun Bhavna Deepa Deepak Divya Farhan Gauri Geeta Harish Imran Isha Jaya Karan Kavita Kiran Lakshmi Manish Meena Mohan Nandini Naveen Nikhil Pooja Pradeep Radha Rajesh Rekha Rohan Sanjay Sara Shreya Sunita Suresh Tara Uma Varun Vikram Zoya".split(" ");
const WOMEN = new Set("Aditi Ananya Anita Asha Bhavna Deepa Divya Gauri Geeta Isha Jaya Kavita Lakshmi Meena Meera Nandini Neha Pooja Priya Radha Rekha Sara Shreya Sunita Tara Uma Zoya".split(" "));
/* The kit draws a portrait from the letters of a name. Take the first one whose hair (long or short) fits the first name. */
const portraitOf = (name) => { const long = WOMEN.has(name.split(" ")[0]); let seed = name, pic = kit.portrait(seed); for (let i = 1; i < 60 && pic.includes("M19%2044c") !== long; i++) pic = kit.portrait((seed = `${name} ${i}`)); return pic; };
const LAST ="Agarwal Bose Chatterjee Das Desai Deshmukh Fernandes Ghosh Gupta Iyer Jain Joshi Khan Kulkarni Kumar Malhotra Mehta Menon Mishra Nair Patel Pillai Rao Reddy Saxena Shah Shetty Singh Sinha Thomas Varma Yadav".split(" ");
const TODO = ["Pay the school fees", "Return the library books", "Order a gas cylinder", "Call the electrician about the fan", "Renew the vehicle insurance", "Buy vegetables for the week", "Send the rent receipt to the landlord", "Book a dentist appointment", "Water the plants", "Update the passbook at the bank", "Pick up the parcel from the gate", "Prepare the slides for Monday", "Get the water filter serviced", "Buy a gift for the wedding", "File the medical bills", "Recharge the metro card", "Submit the leave request", "Fix the kitchen tap", "Get the scooter serviced", "Call Grandma", "Book a table for Saturday", "Print the exam hall ticket", "Collect the dry cleaning", "Pay the society maintenance", "Clean the balcony", "Order printer ink", "Reply to the tax consultant", "Buy batteries for the remote", "Take the car for a pollution check", "Send the photos to Chitra", "Plan the menu for Sunday lunch", "Get passport photos taken", "Compare broadband plans", "Buy new school shoes", "Change the bank PIN", "Order the birthday cake", "Book the community hall", "Return the borrowed ladder", "Finish the project report", "Write to the building manager", "Get the watch repaired", "Buy rice and dal", "Check the train timings", "Close the old savings account", "Sort the winter clothes", "Donate old books", "Ask for a quote for the curtains", "Send the signed form to the office", "Download the bank statement", "Buy a birthday card", "Clean the ceiling fans", "Make a list for the monthly shopping", "Book the vaccination for the dog", "Pay the credit card bill", "Copy the house keys", "Call the bank about the loan", "Take the blood test report to the doctor", "Learn the new recipe", "Buy tickets for the cricket match", "Arrange a taxi to the airport"];

const monthsOn = (at, n) => { const x = new Date(at); x.setMonth(x.getMonth() + n); return x; };
const safeDay = (at) => { const x = new Date(at); if (x.getDate() > 28) x.setDate(28); return x; };
/* People do things by day: a time in the night moves back to the afternoon or evening before, never forward. */
const awake = (at, least = 0) => { const x = new Date(at), h = x.getHours(); if (h < 8) { x.setDate(x.getDate() - 1); x.setHours(h + 14); } else if (h > 21) x.setHours(h - 4); return new Date(Math.max(+x, least)); };
const priceWith =(c, price) => (c.kind === "days" ? 0 : Math.max(0, c.kind === "percent" ? Math.floor((price * (100 - c.value)) / 100) : price - c.value));

/* What a person did, in the right order: nobody does anything between signing out and signing in. */
function historyOf(u, acts, bySelf, r) {
  const out = [{ at: +u.since, what: "Account created", kind: "Account", self: true }, { at: +u.since + 4 * MIN, what: "Email confirmed", kind: "Account", self: true }];
  let last = +u.since + 5 * MIN, inAt = 0;
  if (!acts.length) acts.push({ at: last + 3 * MIN, what: "Reminder settings changed", kind: "Settings" });
  for (const a of acts.sort((x, y) => x.at - y.at)) {
    let at = Math.max(a.at, last + MIN);
    if (!inAt || at - inAt > 29 * DAY || (at - last > 6 * HOUR && r.chance(0.3))) {
      if (inAt && at - inAt <= 29 * DAY && r.chance(0.6)) out.push({ at: last + 2 * MIN, what: "Signed out", kind: "Signing in", self: true });
      inAt = Math.max(last + 3 * MIN, at - r.int(2, 9) * MIN);
      at = Math.max(at, inAt + MIN);
      out.push({ at: inAt, what: "Signed in", kind: "Signing in", self: true });
    }
    out.push({ at, what: a.what, kind: a.kind, self: true });
    last = at;
  }
  u.lastIn = new Date(inAt); u.lastActive = new Date(last);
  return [...out, ...bySelf].sort((x, y) => y.at - x.at).map((e, i) => ({ ...e, id: `h${i}`, at: new Date(e.at) }));
}

/* `past` is for the pages on which the sample person is on Free again: "cancelled" or "missed". The last paid month is over then. */
function makeData(past = "") {
  const r = kit.random(23), now = Date.now(), used = {};
  const plans = [
    { id: "free", name: "Free", price: 0, sms: 0, wa: 0, people: 3, tasks: 50, on: true, star: false },
    { id: "pro", name: "Pro", price: 99, sms: 10, wa: 10, people: 20, tasks: null, on: true, star: true },
    { id: "max", name: "Max", price: 199, sms: 25, wa: 25, people: 20, tasks: null, on: true, star: false },
    { id: "starter", name: "Starter", price: 49, sms: 5, wa: 5, people: 5, tasks: 200, on: false, star: false },
    { id: "student", name: "Student", price: 39, sms: 3, wa: 5, people: 5, tasks: 300, on: false, star: false },
    { id: "launch", name: "Launch offer", price: 29, sms: 5, wa: 5, people: 10, tasks: 500, on: false, star: false },
  ];
  const plan = (id) => plans.find((p) => p.id === id), limits = (p) => ({ sms: p.sms, wa: p.wa, people: p.people, tasks: p.tasks });

  /* People */
  const known = [["Asha Verma", "", 396], ["Rahul Nair", "", 388], ["Priya Sharma", "", 371], ["Neha Kapoor", "", 352], ["Venkatanarasimha Subramanian", "venkatanarasimha.subramanian@example.org", 349], ["Imran Qureshi", "", 347], ["Kavita Rao", "", 344], ["Arjun Menon", "", 341], ["Lakshmi Pillai", "", 338], ["Meera Joshi", "", 336]];
  const users = Array.from({ length: 186 }, (_, i) => {
    const [name, mail, days] = known[i] || [`${r.pick(FIRST)} ${r.pick(LAST)}`, "", 1 + Math.floor(415 * r.next() ** 1.25)];
    const again = (used[name] = (used[name] || 0) + 1);
    const email = mail || `${name.toLowerCase().replace(" ", ".")}${again > 1 ? again : ""}@example.com`;
    return { id: `u${i + 1}`, name, email, age: days, since: kit.day(-days, 10, r.int(0, 50)), photo: i === 0 || r.chance(0.4) ? portraitOf(name) : "", blocked: i > 10 && r.chance(0.025), sub: null, phone: "", ways: { Notification: true, Email: true, SMS: false, WhatsApp: false }, daily: { SMS: null, WhatsApp: null }, sent: { SMS: 0, WhatsApp: 0 }, history: [], news: null };
  });
  const me = users[0];
  Object.assign(me, { phone: "+91 98765 43210", ways: { Notification: true, Email: true, SMS: true, WhatsApp: false }, daily: { SMS: 8, WhatsApp: null }, sent: { SMS: past ? 0 : 2, WhatsApp: 0 } });

  /* Coupons: campaigns, and codes made for one person */
  const coupon = (code, kind, value, made, end, uses, more = {}) => ({ code, kind, value, plan: "", made: kit.day(made, 10), end: end === null ? null : kit.day(end, 23, 59), uses, on: true, usedBy: [], fill: 0, ...more });
  const coupons = [
    coupon("SAVE50", "amount", 50, -400, null, 0), coupon("NEWYEAR20", "percent", 20, -9, 31, 100), coupon("FREE7", "days", 7, -60, 31, 50, { plan: "pro", fill: 14 }), coupon("WELCOME100", "percent", 100, -80, 20, 25, { fill: 11 }),
    coupon("SAVE15", "percent", 15, -120, 60, 80), coupon("DIWALI25", "percent", 25, -75, -47, 100), coupon("MONSOON10", "percent", 10, -190, -120, 60), coupon("HOLI30", "percent", 30, -310, -285, 40), coupon("SUMMER20", "amount", 20, -260, -200, 60),
    coupon("LAUNCH100", "percent", 100, -398, -300, 10, { fill: 10 }), coupon("EARLY40", "amount", 40, -395, -330, 50), coupon("MAXTRIAL14", "days", 14, -30, 14, 30, { plan: "max", fill: 6 }), coupon("RAKHI15", "percent", 15, -140, -128, 40), coupon("ONAM20", "percent", 20, -130, -112, 40),
    coupon("FRIENDS7", "days", 7, -200, null, 0, { plan: "pro", fill: 21, on: false }), coupon("TEACHERS30", "percent", 30, -115, null, 0, { on: false }), coupon("WINTER10", "amount", 10, -40, 45, 70), coupon("MAX50", "percent", 50, -20, 10, 20),
    ...Array.from({ length: 48 }, (_, i) => { const made = -r.int(3, 330), kind = r.pick(["percent", "percent", "days"]); return coupon(`${kind === "days" ? "SORRY" : "THANKS"}${r.int(1000, 9999)}`, kind, kind === "days" ? r.pick([7, 14, 30]) : 100, made, made + 60, 1, { plan: kind === "days" ? "pro" : "", fill: i % 3 ? 1 : 0, on: i % 17 !== 5 }); }),
  ].map((c, i) => ({ ...c, id: `c${i + 1}` }));
  const extra = {}, note = (u, at, what, kind) => (extra[u.id] ??= []).push({ at: +at, what, kind });
  for (const [i, n] of [[0, 34], [17, 3], [33, 12]]) if (users[i].age > n) note(users[i], kit.day(-n, 19, 5), "Data downloaded", "Account");
  for (const c of coupons) for (let k = 0; k < c.fill; k++) {
    const u = users[r.int(10, users.length - 1)], from = Math.max(+c.made, +u.since + DAY), to = Math.min(c.end ? +c.end : now, now) - DAY;
    if (from >= to || c.usedBy.some((x) => x.email === u.email)) { if (c.uses === 1 || c.uses === 10) k -= r.chance(0.98) ? 1 : 0; continue; }
    const at = awake(from + (to - from) * r.next(), from);
    c.usedBy.push({ user: u, email: u.email, at, got: c.kind === "days" ? `${c.value} free days` : "One month at ₹0" });
    note(u, at, "Coupon used", "Plan and payments");
  }

  /* Plans that people have, and every payment since the start */
  const payments = [], pay = (o) => { const p = { coupon: "", state: "Paid", kind: "Renewal", refund: 0, refundAt: null, ...o }; p.email = o.email || o.user.email; payments.push(p); return p; };
  const first = (u, p, price, at) => {
    const fits = coupons.filter((c) => c.kind !== "days" && c.value !== 100 && c.made <= at && (!c.end || c.end >= at) && (!c.uses || c.usedBy.length < c.uses) && priceWith(c, price) > 0);
    const c = fits.length && r.chance(0.45) ? r.pick(fits) : null, amount = c ? priceWith(c, price) : price;
    if (c) c.usedBy.push({ user: u, email: u.email, at, got: `₹${price - amount} off` });
    pay({ user: u, plan: p.name, price, amount, at, coupon: c?.code || "", kind: "First payment" });
  };
  users.forEach((u, i) => {
    if (i === 0 || u.age < 9 || !r.chance(0.46)) return;
    // Some of the first users are still on plans that nobody can buy any more.
    const early = u.age > 260 && i % 3 === 0 ? (i % 2 ? "starter" : "launch") : "", any = u.age > 260 && r.chance(0.25) ? "starter" : r.pick(["pro", "pro", "pro", "max"]);
    const p = plan(early || any), startAge = Math.max(1, u.age - r.int(4, 40)), start = kit.day(-startAge, r.int(11, 21), r.int(0, 59));
    if (start.getDate() > 28) start.setDate(start.getDate() - 3); // Every month has this day, and the renewals don't all fall on the 28th.
    const price = p.id === "pro" && startAge > 300 ? 79 : p.price, months = r.chance(0.36) ? r.int(1, 7) : 99, life = early ? 99 : months;
    let k = 0, missed = false;
    for (; ; k++) {
      const at = monthsOn(start, k);
      if (at > now || k === life || (u.blocked && at > now - 9 * DAY)) break;
      if (k === 0) { first(u, p, price, at); continue; }
      missed = r.chance(0.02);
      pay({ user: u, plan: p.name, price, amount: price, at, state: missed ? "Failed" : "Paid" });
      if (missed) break;
    }
    if (!missed && monthsOn(start, k) > now) u.sub = { plan: p.id, price, limits: limits(p), since: start, next: monthsOn(start, k), state: k === life || u.blocked ? "ends" : "renews", to: null };
  });
  const next = safeDay(kit.day({ cancelled: -19, missed: -1 }[past] ?? 12, 10, 30));
  if (past === "cancelled") note(me, +next - 5 * DAY, "Plan cancelled", "Plan and payments");
  if (past === "missed") pay({ user: me, plan: "Pro", price: 99, amount: 99, at: next, state: "Failed" });
  me.sub = past ? null : { plan: "pro", price: 99, limits: limits(plan("pro")), since: monthsOn(next, -9), next, state: "renews", to: null };
  pay({ user: me, plan: "Pro", price: 99, amount: 49, at: new Date(+monthsOn(next, -9) - 6 * MIN), state: "Failed", coupon: "SAVE50", kind: "First payment" });
  for (let k = 9; k > 0; k--) pay({ user: me, plan: "Pro", price: 99, amount: k === 9 ? 49 : 99, at: monthsOn(next, -k), coupon: k === 9 ? "SAVE50" : "", kind: k === 9 ? "First payment" : "Renewal" });
  coupons[0].usedBy.push({ user: me, email: me.email, at: monthsOn(next, -9), got: "₹50 off" });
  for (const u of users.slice(12).filter((x) => !x.sub && !x.blocked).slice(0, 4)) { const until = kit.day(r.int(10, 60), 23, 59); u.sub = { plan: "pro", price: 0, limits: limits(plan("pro")), since: kit.day(-Math.min(u.age, 6), 12), next: until, state: "gift", to: null }; }
  // Refunds: the last payment, which ended the plan, or one of an earlier month, which didn't.
  for (const p of [...payments]) {
    if (p.state !== "Paid" || p.user === me || !r.chance(0.03)) continue;
    const isLast = !payments.some((x) => x.user === p.user && x.at > p.at), at = +p.at + (isLast ? r.int(1, 8) : r.int(35, 60)) * DAY;
    if (at > now) continue;
    const part = !isLast && r.chance(0.4);
    Object.assign(p, { state: part ? "Partly refunded" : "Refunded", refund: part ? Math.floor(p.amount / 2) : p.amount, refundAt: new Date(at) });
    if (isLast && p.user.sub?.state !== "gift") p.user.sub = null;
  }
  // People who deleted their account: only the records of their payments are left.
  ["sunil.bhatt", "maya.dsouza", "gopal.krishnan", "ritu.arora", "old.user"].forEach((n, i) => { const start = safeDay(kit.day(-330 + i * 30, 15, 12 + i)); for (let k = 0; k <= i + 1; k++) pay({ email: `${n}@example.com`, user: null, plan: "Pro", price: 99, amount: 99, at: monthsOn(start, k), kind: k ? "Renewal" : "First payment" }); });
  pay({ email: "old.user@example.com", user: null, plan: "Pro", price: 99, amount: 99, at: awake(now - 5 * DAY - 3 * HOUR), state: "To refund", kind: "Late charge" });
  const stopped = users.find((u) => u.blocked) || users[40], ended = users.slice(11).find((u) => !u.sub && !u.blocked && u.age > 60);
  pay({ user: stopped, plan: "Pro", price: 99, amount: 99, at: awake(now - 2 * DAY - 5 * HOUR), state: "To refund", kind: "Late charge" });
  pay({ user: ended, plan: "Max", price: 199, amount: 199, at: awake(now - 26 * HOUR), state: "To refund", kind: "Late charge" });
  payments.sort((a, b) => a.at - b.at);
  let invoice = 0;
  // A failed payment and a late charge get no invoice, and use up no number.
  payments.forEach((p, i) => { p.id = `p${i + 1}`; p.planId = plans.find((x) => x.name === p.plan).id; p.invoice = p.state === "Failed" || p.kind === "Late charge" ? "" : `TD-${String(++invoice).padStart(4, "0")}`; });
  /* How many users there were 30 days ago, and on which plan. Kept as numbers only, so that a deleted account doesn't change them. */
  const back = kit.day(-30, 23, 59), then = { users: 0, plans: {} };
  for (const u of users) if (u.since <= back) {
    const paid = payments.filter((p) => p.user === u && p.state !== "Failed" && p.kind !== "Late charge" && p.at <= back && monthsOn(p.at, 1) > back && !(p.refundAt && p.refundAt <= back && p.refund === p.amount)).at(-1);
    const id = u.sub && u.sub.since <= back ? u.sub.plan : paid ? paid.planId : "free";
    then.users += 1; then.plans[id] = (then.plans[id] || 0) + 1;
  }

  /* Tasks */
  const tasks = [], add = (o) => { const t = { id: `t${tasks.length + 1}`, done: false, doneAt: null, due: null, timed: false, remind: null, people: [], archived: null, waiting: false, ...o }; tasks.push(t); return t; };
  const tickAt = (made) => awake(+made + (0.05 + 0.9 * r.next()) * (Math.min(now, +made + 12 * DAY) - made), +made + 20 * MIN);
  const some = (owner, m, text, o = {}) => {
    const made = kit.day(-m, r.int(11, 22), r.int(0, 59)), timed = r.chance(0.4), due = r.chance(0.55) ? kit.day(-m + r.int(1, 16), timed ? r.int(9, 20) : 12, 0) : null, done = r.chance(m > 20 ? 0.84 : 0.35);
    const remind = due && r.chance(0.4) ? new Date(+due - r.int(1, 14) * HOUR) : null;
    return add({ owner, text, made, due, timed: !!due && timed, done, doneAt: done ? tickAt(made) : null, remind: remind > made ? remind : null, ...o });
  };
  const ago = (hours) => awake(now - hours * HOUR), person = (i, mode) => ({ user: users[i], mode });
  [
    ["Book train tickets to Pune", { id: "tpune", due: kit.day(5, 9), timed: true, remind: kit.day(4, 18), people: [person(1, "Edit"), person(2, "View only")] }],
    ["Plan the family lunch on Sunday", { id: "tlunch", due: kit.day(3, 12), people: [person(1, "Update"), person(4, "View only")] }],
    ["Buy milk", { id: "tmilk", people: [person(2, "Update")] }],
    ["Pay the electricity bill", { id: "tbill", due: kit.day(-2, 12), remind: kit.day(-2, 9), made: kit.day(-4, 18, 10) }],
    ["Send the lease papers to the lawyer", { due: kit.day(0, 23, 30), timed: true, people: [person(4, "View only"), person(1, "Edit"), person(3, "Update"), person(6, "View only")] }],
    ["Renew the two-wheeler insurance", { due: kit.day(9, 12), remind: kit.day(8, 9) }],
    ["Collect the school leaving certificate from the office near the old bus stand before it closes for the holidays", { id: "tschool", due: kit.day(1, 17), timed: true }],
    ["Call the plumber", { due: kit.day(-1, 12), done: true, doneAt: ago(20) }],
    ["Buy milk", {}],
    ["Book the badminton court for Saturday", { due: kit.day(2, 7), timed: true, people: [person(7, "Update"), person(8, "Update")] }],
    ["Get a quote for painting the hall", {}],
    ["Return the wrong phone charger", { due: kit.day(-4, 12) }],
    ["Pay the maid's salary", { id: "tmaid", due: kit.day(1, 12), remind: kit.day(1, 8) }],
    ["Take Papa for the eye check-up", { due: kit.day(7, 11), timed: true, remind: kit.day(6, 20), people: [person(2, "Edit")] }],
  ].forEach(([text, o], i) => add({ owner: me, text, made: ago(28 + i * 11), ...o }));
  for (let i = 0; i < 60; i++) { const t = some(me, 8 + Math.floor(i * 6.1), TODO[i % TODO.length]); if (r.chance(0.2)) t.people.push(person(r.int(1, 9), r.pick(MODES))); }
  const toMe = (mode) => [{ user: me, mode }];
  [
    [2, "Buy milk", "Update", { id: "tpriya" }], [1, "Buy milk", "Update", {}],
    [4, "Send the scanned property tax receipts for the last three years to the housing society office before the yearly meeting", "View only", { id: "tvenkat", due: kit.day(1, 17), timed: true }],
    [1, "Set up the projector for Monday's meeting", "Edit", { id: "tprojector", due: kit.day(4, 10), timed: true, remind: kit.day(4, 8, 30) }],
    [3, "Bring the folding chairs to the terrace", "Update", { due: kit.day(-1, 12) }],
    [2, "Order the cake for Grandma's birthday", "Edit", { id: "tcake", due: kit.day(-6, 12), made: kit.day(-9, 17, 20), archived: ago(8) }],
    [6, "Choose the photos for the album", "Edit", { due: kit.day(6, 12) }],
    [null, "Collect money for the society Diwali party", "Update", { id: "tparty", due: kit.day(-20, 12), done: true, doneAt: kit.day(-22, 15), archived: kit.day(-12, 18, 20), made: kit.day(-40, 17) }],
  ].forEach(([o, text, mode, more], i) => add({ owner: o === null ? null : users[o], text, made: ago(5 + i * 13), people: toMe(mode), ...more }));
  for (let i = 0; i < 60; i++) { const t = some(users[1 + (i % 9)], 6 + Math.floor(i * 5.2), TODO[(i * 7 + 3) % TODO.length], { people: toMe(MODES[r.int(0, 2)]) }); if (i % 13 === 6) Object.assign(t, { archived: new Date(+t.made + 5 * DAY), done: false, doneAt: null, remind: null }); if (i % 6 === 0) { const other = users[1 + ((i + 3) % 9)]; if (other !== t.owner) t.people.push({ user: other, mode: "Update" }); } }
  users.forEach((u, i) => { if (i === 0 || r.chance(0.04)) return; const n = Math.min(i < 10 ? 24 : 46, Math.round((u.age / 420) * r.int(4, 55)) + r.int(0, 5)); for (let k = 0; k < n; k++) { const t = some(u, 1 + Math.floor((u.age - 1) * r.next() ** 1.4), r.pick(TODO)), other = users[r.int(10, users.length - 1)]; if (r.chance(0.12) && other !== u && other.since < t.made) t.people.push({ user: other, mode: r.pick(MODES) }); } });
  tasks.sort((a, b) => b.made - a.made);

  /* The history of each user comes from the same tasks and payments */
  for (const u of users) {
    const acts = [...(extra[u.id] || [])], self = [];
    for (const t of tasks) if (t.owner === u) {
      acts.push({ at: +t.made, what: "Task added", kind: "Tasks" });
      if (t.done) acts.push({ at: +t.doneAt, what: "Task ticked", kind: "Tasks" });
      t.people.forEach((_, k) => acts.push({ at: +t.made + (k + 2) * MIN, what: "Task shared", kind: "Sharing" }));
      if (t.archived) acts.push({ at: +t.archived, what: "Task deleted", kind: "Tasks" });
      const span = Math.min(now - HOUR, +t.made + 3 * DAY) - t.made;
      if (span > 0 && r.chance(0.12)) acts.push({ at: +awake(+t.made + span * r.next(), +t.made + 6 * MIN), what: r.pick(["Due date changed", "Task wording changed", "Reminder set", "Reminder settings changed"]), kind: "Tasks" });
      if (span > 0 && r.chance(0.05)) { acts.push({ at: +t.made + 9 * MIN, what: "Task added", kind: "Tasks" }); acts.push({ at: +awake(+t.made + 9 * MIN + span * 0.3, +t.made + 11 * MIN), what: "Task deleted", kind: "Tasks" }); }
    }
    for (const a of acts) if (a.what === "Reminder settings changed") a.kind = "Settings";
    for (const p of payments) if (p.user === u) {
      const what = p.state === "Failed" ? `Payment of ₹${p.amount} failed` : p.kind === "First payment" ? `Paid ₹${p.amount} for ${p.plan}` : p.kind === "Late charge" ? `Late charge of ₹${p.amount}` : `${p.plan} renewed for ₹${p.amount}`;
      (p.kind === "First payment" ? acts : self).push({ at: +p.at, what, kind: "Plan and payments" });
      if (p.state === "Failed" && p.kind === "Renewal") self.push({ at: +p.at + 1000, what: "Moved to Free", kind: "Plan and payments" });
      if (p.refundAt) self.push({ at: +p.refundAt, what: `₹${p.refund} refunded`, kind: "Plan and payments" });
    }
    if (u.blocked) self.push({ at: now - 9 * DAY, what: "Account blocked by the super admin", kind: "Account" });
    u.history = historyOf(u, u.blocked ? acts.filter((a) => a.at < now - 9 * DAY - HOUR) : acts, self, r);
  }

  /* What failed to be sent in the last 30 days, and the notices to everyone */
  const WHY = { SMS: ["The SMS service did not answer for 1 hour", "The number can't be reached", "The number refuses service messages"], WhatsApp: ["This number has no WhatsApp", "The WhatsApp service did not answer for 1 hour"], Email: ["The mailbox is full", "The address doesn't accept mail", "The mail server did not answer for 1 hour"], Notification: ["The device no longer accepts notifications"] };
  const failed = Array.from({ length: 83 }, () => { const way = r.pick(["SMS", "SMS", "WhatsApp", "WhatsApp", "Email", "Email", "Notification"]), at = awake(now - (0.05 + r.next() * 28) * DAY);
    // Only a paid plan has SMS and WhatsApp, so only there such a message can fail.
    const pool = users.filter((u) => u !== me && !u.blocked && u.since < at && (way !== "SMS" && way !== "WhatsApp" || (u.sub && u.sub.since < at)));
    return { user: r.pick(pool), way, kind: way === "Email" ? r.pick(["Reminder", "Task shared", "GST invoice", "Notice to all"]) : way === "Notification" ? r.pick(["Reminder", "Task shared"]) : "Reminder", reason: r.pick(WHY[way]), at }; }).sort((a, b) => b.at - a.at).map((m, i) => ({ ...m, id: `m${i + 1}` }));
  /* Many who pay or once paid have SMS or WhatsApp on, and everyone to whom such a message failed. On Free nobody can switch them on. */
  const q = kit.random(71), textOn = (u, way) => { u.ways[way] = true; u.phone ||= `+91 90000 0${q.int(1000, 9999)}`; };
  for (const u of users.slice(1)) if ((u.sub || payments.some((p) => p.user === u && p.state === "Paid")) && q.chance(0.65)) { const sms = q.chance(0.55); textOn(u, sms ? "SMS" : "WhatsApp"); if (q.chance(0.4)) textOn(u, sms ? "WhatsApp" : "SMS"); if (q.chance(0.3)) u.daily = { SMS: q.int(1, 4), WhatsApp: q.int(1, 4) }; }
  for (const m of failed) if (m.way === "SMS" || m.way === "WhatsApp") textOn(m.user, m.way);
  const says = ["The app will be unavailable on DATE from 01:00 to 02:00.", "You can now see all your GST invoices under Plan and payments.", "Happy Diwali! With DIWALI25 you get 25% off your next plan.", "WhatsApp reminders were late this morning. It is solved.", "Overdue tasks are now marked in red.", "The app was unavailable for 20 minutes today. Nothing was lost.", "Max now has 25 SMS and 25 WhatsApp reminders a day.", "Please check that your mobile number is still right.", "SMS reminders were late yesterday evening. It is solved.", "You can now share a task with up to 20 people on Pro.", "The privacy notice can now be read in Hindi too.", "Welcome to the app! Write to us if something doesn't work."];
  const notices = says.map((text, i) => { const at = i ? kit.day(-6 - i * 34, 11, 5) : new Date(now - 45 * HOUR); return { id: `n${i + 1}`, at, text: text.replace("DATE", kit.date(kit.day(3))), sent: users.filter((u) => u.since <= at).length }; });

  const owner = { name: "Anand Rao", email: "owner@example.com", photo: portraitOf("Anand Rao") };
  const late = payments.filter((p) => p.state === "To refund"), bad = payments.filter((p) => p.state === "Failed").slice(-6);
  const ownerNews = [
    ...late.map((p) => ({ id: `l${p.id}`, title: `Refund ₹${p.amount}`, text: `A late charge for ${p.user ? p.user.name : "a deleted account"}. It gives no plan.`, icon: "coin", tone: "warn", at: p.at, to: `payment/${p.id}` })),
    ...bad.map((p) => ({ id: `f${p.id}`, title: `A renewal of ${p.user.name} failed`, text: `${p.plan}, ₹${p.amount}. The plan is now Free.`, icon: "warning", tone: "bad", at: p.at, to: `payment/${p.id}` })),
    ...users.filter((u) => u.age < 60).map((u) => ({ id: `n${u.id}`, title: `${u.name} signed up`, text: "The email is confirmed.", icon: "addPerson", at: u.since, to: `user/${u.id}` })),
    ...failed.slice(0, 30).map((m) => ({ id: `x${m.id}`, title: `A message to ${m.user.name} failed`, text: `${m.way}: ${m.reason}`, icon: "message", at: m.at, to: "messages" })),
  ].sort((a, b) => b.at - a.at).map((n, i) => ({ ...n, seen: i > 3 }));

  return {
    then, unsure: false, fileAt: null, plans, users, me, coupons, payments: payments.reverse(), tasks, failed, notices, owner, ownerNews, last: tasks.length, invoice,
    offered: { Notification: true, Email: true, SMS: true, WhatsApp: true }, start: { SMS: 5, WhatsApp: 5 }, contact: { name: "Meera Iyer", email: "privacy@example.com" }, rep: { name: "Lena Vogt", email: "eu-contact@example.com" }, gst: { seller: "To-do list", address: "12 Sample Street, Bengaluru 560001", number: "29ABCDE1234F1Z5", code: "998315", rate: 18 },
    offline: false, wait: [], permit: "ask", broken: false, failSave: false, draft: "", adding: false, picking: "", picks: new Set(), pickView: "", refused: [],closed: [], paying: null, planNote: null,
    doors: { person: { wrong: 0, until: 0 }, admin: { wrong: 0, until: 0 } }, doorNote: null, pending: null, sentTo: "asha.verma@example.com", mail: me.email, newMail: "", codes: { account: {}, number: { "+91 91234 56780": 5 } }, code: null,
  };
}
