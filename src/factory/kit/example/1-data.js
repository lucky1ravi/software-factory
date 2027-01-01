/* Made-up data: the same every time, and as much as a real workshop has after half a year. */
const FIRST = "Alma Anton Aylin Ben Clara David Elif Emil Emma Erik Farid Finn Greta Hana Ida Jakob Jana Jonas Karla Lea Leo Lina Luca Mara Marek Max Mia Nele Noah Nora Oskar Paul Pia Rosa Sami Sofia Theo Tilda Tom Yara".split(" ");
const LAST = "Albrecht Arslan Bauer Becker Brandt Demir Engel Fischer Frank Graf Hahn Haas Jansen Kaya Keller Klein Koch Kowalski Krause Lang Lorenz Maier Neumann Otto Peters Roth Sauer Schulz Seidel Simon Vogel Weber Winter Wolf Yilmaz Ziegler".split(" ");
const BIKES = ["City bike, blue", "Cargo bike", "E-bike, 28 inch", "Racing bike", "Child's bike, 20 inch", "Mountain bike", "Folding bike", "Touring bike, green"];
const STATES = ["Booked", "In work", "Waits for a part", "Ready", "Picked up", "Cancelled"];
const SAID = { Booked: " is booked", "In work": " is in work", "Waits for a part": " waits for a part", Ready: " is ready", "Picked up": " was picked up", Cancelled: ": the repair is cancelled" };
const TONE = { Booked: "main", "In work": "warn", "Waits for a part": "bad", Ready: "good", "Picked up": "", Cancelled: "" };
const NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const PLACE = { name: "Harbour Bikes, Quay 4", phone: "0151 555 0100", until: 18 };

/* Opening days. A day is counted from today: 0 is today, 1 tomorrow, -1 yesterday. */
const opens = (hours, n) => hours[NAMES[kit.day(n).getDay()]];
// The first open day from `n` on. Without one in the next two months, null.
const openFrom = (hours, n) => { for (let day = n; day < n + 60; day++) if (opens(hours, day)) return day; return null; };
/* When a step of a repair happened, so that every page and every message names the same time. */
const AFTER = { "In work": 0, "Waits for a part": 1, Ready: 1.5, "Picked up": 2.5 };
// A repair can be cancelled only until the work begins, so that step lies before the booked time.
const stepAt = (x, step) => (step === "Booked" ? x.made : step === "Cancelled" ? new Date(Math.min(+x.made + 20 * 3600000, +x.at - 2 * 3600000)) : new Date(Math.min(+x.at + AFTER[step] * 3600000, Date.now() - 600000)));

function makeData() {
  const r = kit.random(41), used = {}, now = new Date();
  const hours = { Monday: true, Tuesday: true, Wednesday: true, Thursday: true, Friday: true, Saturday: false, Sunday: false };
  const services = [
    ["Yearly check", 59, 60, "Brakes, gears, light and screws, with a test ride"], ["Flat tyre", 24, 30, "New tube, and a look at the tyre"], ["Brakes", 45, 45, "New pads and a new cable where needed"],
    ["Gears", 49, 60, "Cleaned, set and tried out"], ["Battery test", 35, 40, "For e-bikes. You get the result on paper"], ["Wheel", 39, 60, "Made straight again, with new spokes"],
  ].map(([name, price, minutes, about], i) => ({ id: `s${i + 1}`, name, price, minutes, about, star: i === 0, on: true }));
  const customers = Array.from({ length: 286 }, (_, i) => {
    const name = `${r.pick(FIRST)} ${r.pick(LAST)}`, again = (used[name] = (used[name] || 0) + 1), age = Math.floor(720 * r.next() ** 1.2);
    return { id: `c${i + 1}`, name, email: `${name.toLowerCase().replace(" ", ".")}${again > 1 ? again : ""}@example.com`, phone: `0151 555 ${String(1000 + i)}`, since: kit.day(-age, 10), photo: i === 0 || r.chance(0.4) ? kit.portrait(name) : "", blocked: r.chance(0.02) };
  });
  Object.assign(customers[0], { name: "Greta Haas", email: "greta.haas@example.com", since: kit.day(-611, 10), blocked: false });
  // Bikes come in on open days only: seven days of bookings ahead, fewer the further away, and half a year back, a few more each season.
  const ahead = [], behind = [];
  for (let n = 1; ahead.length < 7; n++) if (opens(hours, n)) ahead.unshift(n);
  for (let n = 0; n > -196; n--) if (opens(hours, n)) behind.push(n);
  // `ago` counts open days: 0 is today, 1 the last day before today on which the workshop was open.
  const days = [...ahead.map((n, i) => [n, 2 + i, 0]), ...behind.map((n, i) => [n, i < 20 ? 9 : i < 60 ? 7 : 6, i + (behind[0] ? 1 : 0)])].flatMap(([n, many, ago]) => Array.from({ length: many }, () => [n, ago]));
  const last = behind.find((n) => n < 0), ready = days.findIndex(([n]) => n === last);
  const repairs = days.map(([n, ago], i) => {
    // Every number is drawn each time, so that the data is the same at every hour of the day.
    const drawn = r.pick([0, 0, 1, 1, 1, 2, 3, 4, 5].map((k) => services[k])), hour = r.int(8, 15), half = r.pick([0, 30]), at = i === ready ? kit.day(n, 9) : kit.day(n, hour, half);
    const fresh = r.pick(["In work", "In work", "Ready", "Waits for a part"]), recent = r.pick(["Ready", "Picked up", "Picked up"]), gone = r.chance(0.05), parts = r.chance(0.3), cost = r.int(6, 80);
    // The person this prototype signs in as has one bike that is ready, one that is booked, and older repairs that are done.
    const own = i === ready || i % 60 === 4, made = kit.day(Math.min(n, 0) - r.int(1, 6), r.int(8, 20)), other = r.pick(customers.filter((c, k) => k && c.since < made)), any = r.pick(BIKES);
    const state = i === ready ? "Ready" : at > now ? "Booked" : ago < 6 ? (own ? "Picked up" : ago < 2 ? fresh : recent) : gone ? "Cancelled" : "Picked up";
    const extra = parts && !["Booked", "Cancelled"].includes(state) ? cost : 0, customer = own ? customers[0] : other, bike = own ? BIKES[i % 120 === 4 ? 0 : 1] : any;
    // Only a bike with a battery gets its battery tested.
    const service = drawn === services[4] && !bike.startsWith("E-bike") ? services[3] : drawn;
    return { id: `r${2000 - i}`, number: `R-${2000 - i}`, at, made, customer, bike, service, extra, price: service.price + extra, state, paid: state === "Picked up" };
  });
  // What a person was told, the newest first, each at the time of the step that it reports. `seen` decides what is new at the bell.
  const newest = (list) => list.sort((a, b) => b.at - a.at).map((n, i) => ({ ...n, seen: i > 1 }));
  const news = newest(repairs.filter((x) => x.customer === customers[0]).slice(0, 30).map((x) => ({ id: `n${x.id}`, title: `${x.bike}${SAID[x.state]}`, text: `${x.number}, ${x.service.name}`, icon: x.state === "Ready" ? "check" : x.state === "Booked" ? "calendar" : "again", tone: x.state === "Ready" ? "good" : "", at: stepAt(x, x.state), to: `my-repair/${x.id}` })));
  const ownerNews = newest(repairs.filter((x) => kit.apart(x.made) > -21).flatMap((x) => [{ id: `b${x.id}`, title: `${x.customer.name} booked a repair`, text: `${x.bike}, ${x.service.name}`, icon: "calendar", at: x.made, to: `repair/${x.id}` }, ...(x.state === "Cancelled" ? [{ id: `c${x.id}`, title: `${x.customer.name} cancelled a repair`, text: `${x.bike}, ${x.service.name}`, icon: "block", tone: "warn", at: stepAt(x, "Cancelled"), to: `repair/${x.id}` }] : [])]));
  const owner = { name: "Jonas Brandt", email: "jonas@example.com", phone: "0151 555 2000", photo: kit.portrait("Jonas Brandt") };
  // How each of the two signs in, and where they are signed in at the moment.
  const sign = {
    customer: { email: customers[0].email, changed: kit.day(-41, 19), devices: [{ id: "d1", icon: "phone", title: "Safari on iPhone", here: true }, { id: "d2", icon: "screen", title: "Chrome on Windows", at: kit.day(-12, 19, 40) }] },
    owner: { email: owner.email, changed: kit.day(-133, 8), devices: [{ id: "d1", icon: "screen", title: "Chrome on Windows", here: true }, { id: "d2", icon: "phone", title: "Chrome on Android", at: kit.day(-2, 7, 55) }, { id: "d3", icon: "screen", title: "Safari on Mac", at: kit.day(-26, 21, 5) }] },
  };
  return { news, ownerNews, owner, services, customers, repairs, me: customers[0], want: "", full: false, hours, tell: { ready: true }, sign, next: 2001 };
}

/* The next eight days that can be booked. Days on which the workshop is closed aren't among them. */
const nextDays = (d) => {
  const list = [];
  for (let n = 1; list.length < 8 && n < 60; n++) {
    if (!opens(d.hours, n)) continue;
    const at = kit.day(n, 12);
    list.push({ id: String(n), at, title: NAMES[at.getDay()].slice(0, 3), text: `${at.getDate()} ${at.toLocaleString("en-GB", { month: "short" })}`, off: list.length === 1 || (d.full && list.length < 5) });
  }
  return list;
};
const times = (day) => Array.from({ length: 9 }, (_, i) => ({ id: `${8 + i}`, title: `${String(8 + i).padStart(2, "0")}:00`, off: (i * 5 + Number(day) * 3) % 7 < 2 }));
/* The opening days in words, such as "Monday to Friday, 08:00 to 18:00". */
const openText = (hours) => {
  const week = [...NAMES.slice(1), NAMES[0]], on = week.filter((name) => hours[name]), row = on.every((name, i) => !i || week.indexOf(name) === week.indexOf(on[i - 1]) + 1);
  return on.length ? `${on.length > 2 && row ? `${on[0]} to ${on.at(-1)}` : on.join(", ").replace(/, ([^,]*)$/, " and $1")}, 08:00 to ${PLACE.until}:00` : "Closed at the moment";
};
/* Booked repairs on a day that is closed now, and how many are booked on one day of the week. */
const onClosedDay = (d) => (x) => x.state === "Booked" && !opens(d.hours, kit.apart(x.at));
const bookedOn = (d, name) => d.repairs.filter((x) => x.state === "Booked" && NAMES[x.at.getDay()] === name).length;
