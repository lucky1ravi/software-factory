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
    return { id: `c${i + 1}`, name, email: `${name.toLowerCase().replace(" ", ".")}${again > 1 ? again : ""}@example.com`, phone: `0151 555 ${String(1000 + i)}`, since: kit.day(-age, 10), blocked: r.chance(0.02) };
  });
  Object.assign(customers[0], { name: "Greta Haas", email: "greta.haas@example.com", since: kit.day(-611, 10), blocked: false });
  const repairs = Array.from({ length: 934 }, (_, i) => {
    const day = 9 - Math.floor(i / 7), service = r.pick([0, 0, 1, 1, 1, 2, 3, 4, 5].map((n) => services[n]));
    const state = day > 0 ? "Booked" : day > -2 ? r.pick(["In work", "In work", "Ready", "Waits for a part"]) : day > -6 ? r.pick(["Ready", "Picked up", "Picked up"]) : r.chance(0.05) ? "Cancelled" : "Picked up";
    const extra = r.chance(0.3) ? r.int(6, 80) : 0;
    return { id: `r${2000 - i}`, number: `R-${2000 - i}`, at: kit.day(day, r.int(8, 16), r.pick([0, 30])), customer: i % 60 === 4 ? customers[0] : r.pick(customers), bike: r.pick(BIKES), service, extra, price: service.price + extra, state, paid: state === "Picked up" };
  });
  return { services, customers, repairs, me: customers[0], full: false, hours: { Monday: true, Tuesday: true, Wednesday: true, Thursday: true, Friday: true, Saturday: false }, tell: { ready: true, before: true, news: false } };
}
