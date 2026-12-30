/* Made-up data: the same every time, and as much as a real workshop has after two years. */
const FIRST = "Alma Anton Aylin Ben Clara David Elif Emil Emma Erik Farid Finn Greta Hana Ida Jakob Jana Jonas Karla Lea Leo Lina Luca Mara Marek Max Mia Nele Noah Nora Oskar Paul Pia Rosa Sami Sofia Theo Tilda Tom Yara".split(" ");
const LAST = "Albrecht Arslan Bauer Becker Brandt Demir Engel Fischer Frank Graf Hahn Haas Jansen Kaya Keller Klein Koch Kowalski Krause Lang Lorenz Maier Neumann Otto Peters Roth Sauer Schulz Seidel Simon Vogel Weber Winter Wolf Yilmaz Ziegler".split(" ");
const BIKES = ["City bike, blue", "Cargo bike", "E-bike, 28 inch", "Racing bike", "Child's bike, 20 inch", "Mountain bike", "Folding bike", "Touring bike, green"];
const STATES = ["Booked", "In work", "Waits for a part", "Ready", "Picked up", "Cancelled"];
const TONE = { Booked: "main", "In work": "warn", "Waits for a part": "bad", Ready: "good", "Picked up": "", Cancelled: "" };

function makeData() {
  const r = kit.random(41), used = {};
  const services = [
    ["Yearly check", 59, 60, "Brakes, gears, light and screws, with a test ride"], ["Flat tyre", 24, 30, "New tube, and a look at the tyre"], ["Brakes", 45, 45, "New pads and a new cable where needed"],
    ["Gears", 49, 60, "Cleaned, set and tried out"], ["E-bike battery test", 35, 40, "You get the result on paper"], ["Wheel", 39, 60, "Made straight again, with new spokes"],
  ].map(([name, price, minutes, about], i) => ({ id: `s${i + 1}`, name, price, minutes, about, star: i === 0, on: true }));
  const customers = Array.from({ length: 286 }, (_, i) => {
    const name = `${r.pick(FIRST)} ${r.pick(LAST)}`, again = (used[name] = (used[name] || 0) + 1), age = Math.floor(720 * r.next() ** 1.4);
    return { id: `c${i + 1}`, name, email: `${name.toLowerCase().replace(" ", ".")}${again > 1 ? again : ""}@example.com`, phone: `0151 555 ${String(1000 + i)}`, since: kit.day(-age, 10), photo: i === 0 || r.chance(0.4) ? kit.portrait(name) : "", blocked: r.chance(0.02) };
  });
  Object.assign(customers[0], { name: "Greta Haas", email: "greta.haas@example.com", since: kit.day(-611, 10), blocked: false });
  const repairs = Array.from({ length: 934 }, (_, i) => {
    const day = 9 - Math.floor(i / 7), service = r.pick([0, 0, 1, 1, 1, 2, 3, 4, 5].map((n) => services[n]));
    const at = i === 64 ? kit.day(-1, 9) : kit.day(day, r.int(8, 16), r.pick([0, 30]));
    const state = i === 64 ? "Ready" : at > new Date() ? "Booked" : day > -2 ? r.pick(["In work", "In work", "Ready", "Waits for a part"]) : day > -6 ? r.pick(["Ready", "Picked up", "Picked up"]) : r.chance(0.05) ? "Cancelled" : "Picked up";
    const extra = r.chance(0.3) && !["Booked", "Cancelled"].includes(state) ? r.int(6, 80) : 0;
    const customer = i % 60 === 4 ? customers[0] : r.pick(customers), bike = r.pick(BIKES);
    return { id: `r${2000 - i}`, number: `R-${2000 - i}`, at, made: kit.day(day - r.int(2, 6), r.int(8, 20)), customer, bike: customer === customers[0] ? BIKES[i % 120 === 4 ? 0 : 1] : bike, service, extra, price: service.price + extra, state, paid: state === "Picked up" };
  });
  // What a person was told, the newest first. `seen` decides what is new at the bell.
  const mine = repairs.filter((x) => x.customer === customers[0]).slice(0, 30);
  const news = mine.map((x, i) => ({ id: `n${x.id}`, title: x.state === "Ready" ? `${x.bike} is ready` : x.state === "Booked" ? `${x.bike} is booked` : `${x.bike}: ${x.state.toLowerCase()}`, text: `${x.number}, ${x.service.name}`, icon: x.state === "Ready" ? "check" : x.state === "Booked" ? "calendar" : "again", tone: x.state === "Ready" ? "good" : "", at: kit.day(-1 - i * 3, 16 - (i % 6), 12), seen: i > 1, to: `my-repair/${x.id}` }));
  const ownerNews = [...repairs.filter((x) => x.state === "Waits for a part").slice(0, 3).map((x, i) => ({ id: `w${x.id}`, title: `${x.bike} waits for a part`, text: `${x.number}, ${x.customer.name}`, icon: "warning", tone: "warn", at: kit.day(-1 - i, 11, 40), seen: false, to: `repair/${x.id}` })), ...repairs.filter((x) => x.state === "Booked").slice(0, 5).map((x, i) => ({ id: `b${x.id}`, title: `${x.customer.name} booked a repair`, text: `${x.bike}, ${x.service.name}`, icon: "calendar", at: kit.day(-4 - i, 15, 5), seen: true, to: `repair/${x.id}` }))];
  const owner = { name: "Jonas Brandt", email: "jonas@example.com", phone: "0151 555 2000", language: "English", photo: kit.portrait("Jonas Brandt") };
  return { news, ownerNews, owner, services, customers, repairs, me: customers[0], want: "", full: false, hours: { Monday: true, Tuesday: true, Wednesday: true, Thursday: true, Friday: true, Saturday: false, Sunday: false }, tell: { ready: true } };
}

/* The next days and times that can be booked. */
const NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const nextDays = (d) => Array.from({ length: 12 }, (_, i) => {
  const at = kit.day(i + 1, 12), open = d.hours[NAMES[at.getDay()]], full = open && (i === 1 || (d.full && i < 6));
  return { id: String(i + 1), at, title: `${NAMES[at.getDay()].slice(0, 3)} ${at.getDate()} ${at.toLocaleString("en-GB", { month: "short" })}`, text: open ? (full ? "Full" : "Free") : "Closed", off: !open || full };
});
const times = (day) => Array.from({ length: 9 }, (_, i) => ({ id: `${8 + i}`, title: `${String(8 + i).padStart(2, "0")}:00`, off: (i * 5 + Number(day) * 3) % 7 < 2 }));
