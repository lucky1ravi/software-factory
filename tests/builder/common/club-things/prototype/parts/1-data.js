/* Made-up things and loans, the same every time. */
const WHO = "Asha Rao,Ben Okafor,Clara Lind,Dev Shah,Elif Demir,Farid Nasser,Greta Holm,Hana Sato,Ivo Marin,Jana Novak".split(",");
const KINDS = "Tent,Drum,Cable reel,Ladder,Projector,Folding table,Coffee urn,Tool box,Banner,Speaker,Lantern,Cool box".split(",");
const PLACES = "Shelf A,Shelf B,Cellar,Office,Shed".split(",");
const TONES = { In: "good", Lent: "main", Late: "bad" };

function makeData() {
  const r = kit.random(7);
  const things = Array.from({ length: 180 }, (_, i) => {
    const loans = Array.from({ length: r.int(0, 5) }, (_x, n) => {
      const from = kit.day(-(n + 1) * 24 - r.int(0, 9)), until = kit.day(kit.apart(from) + 10);
      return { id: `l${i}-${n}`, who: r.pick(WHO), from, until, back: kit.day(kit.apart(from) + r.int(3, 12)) };
    });
    if (r.chance(0.25)) {
      const from = kit.day(-r.int(1, 9));
      loans.unshift({ id: `l${i}-now`, who: r.pick(WHO), from, until: kit.day(kit.apart(from) + r.int(5, 14)), back: null });
    }
    return { id: `t${i + 1}`, name: `${KINDS[i % KINDS.length]} ${Math.floor(i / KINDS.length) + 1}`, place: r.pick(PLACES), note: r.chance(0.2) ? "Check it when it comes back" : "", loans };
  });
  return { things };
}
const loanNow = (t) => t.loans.find((l) => !l.back);
const stateOf = (t) => { const l = loanNow(t); return !l ? "In" : kit.apart(l.until) < 0 ? "Late" : "Lent"; };
