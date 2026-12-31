/* Made-up items and people, the same every time. */
const TEAM = "Asha Rao,Ben Okafor,Clara Lind,Dev Shah,Elif Demir,Farid Nasser,Greta Holm,Hana Sato".split(",");
const MODELS = { Laptop: ["ThinkPad 14", "MacBook Air", "Latitude 7450"], Phone: ["Pixel 9", "iPhone 16"], Screen: ["Dell 27 inch", "LG 32 inch"], Other: ["Docking station", "Headset"] };
const KINDS = Object.keys(MODELS);

function makeData() {
  const r = kit.random(11);
  const items = Array.from({ length: 160 }, (_, i) => {
    const kind = r.pick(KINDS);
    return { id: `i${i + 1}`, number: `EQ-${String(i + 1).padStart(4, "0")}`, name: r.pick(MODELS[kind]), kind, note: r.chance(0.2) ? "Has a scratch on the lid" : "", holder: r.chance(0.6) ? r.pick(TEAM) : "" };
  });
  return { items };
}
const itemOf = (id) => kit.data.items.find((i) => i.id === id);
const holderOf = (i) => (i.holder ? kit.esc(i.holder) : kit.badge("Free", "good"));
