/* Made-up items and people, the same every time. */
const TEAM = "Asha Rao,Ben Okafor,Clara Lind,Dev Shah,Elif Demir,Farid Nasser,Greta Holm,Hana Sato".split(",");
const MODELS = { Laptop: ["ThinkPad 14", "MacBook Air", "Latitude 7450"], Phone: ["Pixel 9", "iPhone 16"], Screen: ["Dell 27 inch", "LG 32 inch"], Other: ["Docking station", "Headset"] };
const KINDS = Object.keys(MODELS);

/* Who had an item, the newest first. While somebody has it, the first one has no end. */
function makeLoans(r, holder) {
  let day = -r.int(1, 60);
  const loans = holder ? [{ who: holder, from: kit.day(day, 10), until: null }] : [];
  for (let n = r.int(1, 4); n; n--) {
    const until = day - r.int(1, 20);
    day = until - r.int(10, 90);
    loans.push({ who: r.pick(TEAM), from: kit.day(day, 10), until: kit.day(until, 16) });
  }
  return loans;
}

function makeData() {
  const r = kit.random(11);
  const items = Array.from({ length: 160 }, (_, i) => {
    const kind = r.pick(KINDS), holder = r.chance(0.6) ? r.pick(TEAM) : "";
    return { id: `i${i + 1}`, number: `EQ-${String(i + 1).padStart(4, "0")}`, name: r.pick(MODELS[kind]), kind, note: r.chance(0.2) ? "Has a scratch on the lid" : "", holder, loans: makeLoans(r, holder) };
  });
  return { items };
}
const itemOf = (id) => kit.data.items.find((i) => i.id === id);
const holderOf = (i) => (i.holder ? kit.esc(i.holder) : kit.badge("Free", "good"));
