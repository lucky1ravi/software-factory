/* The kit: frame, parts and behaviour of a prototype. No internet, no package.
   guide.md says how to use it. The marks data-part, data-frame, data-total and data-few
   are for the program that tries every page out (src/factory/browser.py). */
"use strict";
const kit = (() => {
  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
  const at = (o) => Object.entries(o).filter(([, v]) => v !== undefined && v !== null && v !== false)
    .map(([k, v]) => ` ${k}="${v === true ? "" : esc(v)}"`).join("");
  const val = (v, ...a) => (typeof v === "function" ? v(...a) : v);

  /* ---------- pictures ---------- */
  const ring = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0 ${r} ${r} 0 1 0 ${-2 * r} 0`;
  const box = (x, y, w, h, r) => `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 1 ${-r} ${r}h${2 * r - w}a${r} ${r} 0 0 1 ${-r} ${-r}v${2 * r - h}a${r} ${r} 0 0 1 ${r} ${-r}z`;
  const ICONS = {
    home: "M4 11.2 12 4.5l8 6.7v7.3a1.5 1.5 0 0 1-1.5 1.5H15v-5.5H9V20H5.5A1.5 1.5 0 0 1 4 18.5z",
    chart: `${box(4, 4, 16, 16, 2.5)}M8.3 15.8v-3.3M12 15.8V8.3M15.7 15.8v-5.3`,
    people: `${ring(9, 8.2, 3.2)}M3.2 19.5c.3-3.3 2.6-5.3 5.8-5.3s5.5 2 5.8 5.3M15.6 5.3a3.2 3.2 0 0 1 0 5.8M17.5 14.7c2 .7 3.1 2.4 3.3 4.8`,
    person: `${ring(12, 8, 3.6)}M5 20c.4-3.8 3.2-6 7-6s6.6 2.2 7 6`,
    addPerson: `${ring(9.5, 8.2, 3.2)}M3.7 19.5c.3-3.3 2.6-5.3 5.8-5.3s5.5 2 5.8 5.3M18 8v6M15 11h6`,
    layers: "M12 4l8.5 4.3L12 12.6 3.5 8.3zM4 12.2l8 4 8-4M4 15.9l8 4 8-4",
    ticket: "M4 8.5A1.5 1.5 0 0 1 5.5 7h13A1.5 1.5 0 0 1 20 8.5v1.7a1.8 1.8 0 0 0 0 3.6v1.7a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 15.5v-1.7a1.8 1.8 0 0 0 0-3.6zM14 7.5v1.2M14 11.4v1.2M14 15.3v1.2",
    card: `${box(3.5, 5.5, 17, 13, 2)}M3.5 10h17M7 14.8h3`,
    message: "M6.5 4.5h11A2.5 2.5 0 0 1 20 7v7a2.5 2.5 0 0 1-2.5 2.5h-6L7 20v-3.5h-.5A2.5 2.5 0 0 1 4 14V7a2.5 2.5 0 0 1 2.5-2.5z",
    mail: `${box(3.5, 5.5, 17, 13, 2)}M4.5 7.5 12 13l7.5-5.5`,
    horn: "M4 10v4l3 .5L15.5 19V5L7 9.5zM7 14.5 8.5 19.5h2.3L9.6 15M18.5 9.5a3.5 3.5 0 0 1 0 5",
    sliders: `M4 7h8.8M17.2 7H20M4 17h2.8M11.2 17H20${ring(15, 7, 2.2)}${ring(9, 17, 2.2)}`,
    bell: "M6.3 10.2a5.7 5.7 0 0 1 11.4 0c0 4 1.8 5.8 1.8 5.8h-15s1.8-1.8 1.8-5.8M10 19.3a2.2 2.2 0 0 0 4 0",
    calendar: `${box(4, 5.5, 16, 14.5, 2)}M4 10h16M8.5 3.5v4M15.5 3.5v4`,
    sun: `${ring(12, 12, 3.8)}M12 3.5v2M12 18.5v2M3.5 12h2M18.5 12h2M6 6l1.4 1.4M16.6 16.6 18 18M6 18l1.4-1.4M16.6 7.4 18 6`,
    list: "M10.5 6.5H20M10.5 12H20M10.5 17.5H20M4 6.7l1.3 1.3L7.7 5.5M4 12.2l1.3 1.3 2.4-2.5M4 17.7 5.3 19l2.4-2.5",
    inbox: "M4 13.5 6.5 6h11L20 13.5V18a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 18zM4 13.5h4.5l1.2 2.3h4.6l1.2-2.3H20",
    send: "M20.3 3.7 3.5 10.3l6.7 3.5 3.5 6.7zM20.3 3.7 10.2 13.8",
    star: "M12 4l2.4 5 5.4.7-4 3.8 1 5.4-4.8-2.6-4.8 2.6 1-5.4-4-3.8 5.4-.7z",
    trash: "M5 7h14M9.5 7V4.8h5V7M7 7l.8 12a1.3 1.3 0 0 0 1.3 1.2h5.8a1.3 1.3 0 0 0 1.3-1.2L17 7M10.3 10.8v5.6M13.7 10.8v5.6",
    lock: `${box(5.5, 10.5, 13, 9.5, 2)}M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5M12 14.3v2`,
    block: `${ring(12, 12, 8.3)}M6.3 6.3l11.4 11.4`,
    gift: `${box(4.5, 9, 15, 11, 1.5)}M3.5 9h17M12 9v11M12 9c-3.5 0-5-1.2-5-2.8S9 3.8 10 4.8 12 9 12 9zM12 9c3.5 0 5-1.2 5-2.8S15 3.8 14 4.8 12 9 12 9z`,
    eye: `M2.8 12S6 5.8 12 5.8 21.2 12 21.2 12 18 18.2 12 18.2 2.8 12 2.8 12z${ring(12, 12, 2.7)}`,
    globe: `${ring(12, 12, 8.3)}M3.7 12h16.6M12 3.7c2.4 2.4 3.6 5.2 3.6 8.3s-1.2 5.9-3.6 8.3c-2.4-2.4-3.6-5.2-3.6-8.3S9.6 6.1 12 3.7z`,
    help: `${ring(12, 12, 8.3)}M9.7 9.5a2.4 2.4 0 1 1 3.4 2.2c-.8.4-1.1.9-1.1 1.7M12 16.3h.01`,
    info: `${ring(12, 12, 8.3)}M12 11v5M12 8h.01`,
    shield: "M12 3.5l7 2.5v5.5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z",
    clock: `${ring(12, 12, 8.3)}M12 7.3V12l3.2 2`,
    phone: `${box(7, 3, 10, 18, 2.2)}M11 18h2`,
    screen: `${box(3.5, 4.8, 17, 11.5, 1.8)}M9 20h6M12 16.3V20`,
    warning: "M12 4.2 20.8 19.3H3.2zM12 10v4.2M12 16.7h.01",
    coin: `${box(3.5, 6, 17, 12, 2)}${ring(12, 12, 2.6)}M6.8 9.2h.01M17.2 14.8h.01`,
    growth: "M4 17l5.5-5.5 3.5 3.5L20 8M15 8h5v5",
    pulse: "M3.5 12.5h4l2.5-7 4 13 2.5-6h4",
    archive: "M4.5 8.5h15V18a1.5 1.5 0 0 1-1.5 1.5H6A1.5 1.5 0 0 1 4.5 18zM3.5 4.5h17v4h-17zM10 12.5h4",
    edit: "M4.8 19.2l.8-3.9L15.7 5.2a1.7 1.7 0 0 1 2.4 0l.7.7a1.7 1.7 0 0 1 0 2.4L8.7 18.4zM13.8 7.1l3.1 3.1",
    copy: `${box(8.5, 8.5, 11, 11, 1.8)}M15.5 8.5V6A1.5 1.5 0 0 0 14 4.5H6A1.5 1.5 0 0 0 4.5 6v8A1.5 1.5 0 0 0 6 15.5h2.5`,
    table: `${box(4, 5, 16, 14, 2)}M4 9.8h16M4 14.4h16M10 9.8V19`,
    search: `${ring(10.8, 10.8, 6.3)}M15.5 15.5l4.5 4.5`,
    plus: "M12 5v14M5 12h14", close: "M6.5 6.5l11 11M17.5 6.5l-11 11", check: "M5 12.7l4.3 4.3L19 7.3",
    more: `${ring(5.5, 12, 0.7)}${ring(12, 12, 0.7)}${ring(18.5, 12, 0.7)}`, menu: "M4 6.5h16M4 12h16M4 17.5h16",
    right: "M9.5 6l6 6-6 6", left: "M14.5 6l-6 6 6 6", down: "M6.5 9.5l5.5 5.5 5.5-5.5",
    arrowUp: "M12 19V5M6.5 10.5 12 5l5.5 5.5", arrowDown: "M12 5v14M6.5 13.5 12 19l5.5-5.5",
    leave: "M13.5 4.5h4A1.5 1.5 0 0 1 19 6v12a1.5 1.5 0 0 1-1.5 1.5h-4M10 8l-4 4 4 4M6 12h8.5",
    panel: `${box(4, 5, 16, 14, 2)}M9.6 5v14`,
    camera: `M4 9a1.5 1.5 0 0 1 1.5-1.5h2.3L9.2 5h5.6l1.4 2.5h2.3A1.5 1.5 0 0 1 20 9v8.5a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5z${ring(12, 12.9, 3.2)}`,
    again: "M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4v4.5H15",
  };
  const icon = (name, size = 19) => `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICONS[name] || ICONS.info}"/></svg>`;

  /* ---------- what the kit remembers ---------- */
  let app, data, now = { name: "", args: [] }, back = null, painted = "", seen = "";
  const ui = { out: new Set(), tables: {}, forms: {}, picks: {}, over: null, menu: null, find: null, side: false, slim: false, read: new Set(), phone: false, toasts: [], tried: new Set() };
  const defs = { tables: {}, forms: {}, menus: {}, charts: {} };
  const root = () => document.getElementById("kit");
  const page = () => app.pages[now.name];
  const who = () => app.who[page().who];
  const plain = (name) => String(name).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  const href = (to) => `#${to.split("/").map((part, n) => (n ? plain(part) : part)).join("--")}`;
  const go = (to) => { ui.menu = ui.over = ui.find = null; ui.side = false; if (location.hash === href(to)) return draw(); location.hash = href(to); seen = location.hash; return read(); };

  /* ---------- dates, money, made-up data ---------- */
  const DAY = 86400000;
  let today = new Date();
  const day = (n = 0, hour = 9, minute = 0) => { const d = new Date(today); d.setDate(d.getDate() + n); d.setHours(hour, minute, 0, 0); return d; };
  const words = (d, how) => new Intl.DateTimeFormat(app?.language || "en-GB", how).format(d);
  const date = (d) => words(d, { day: "numeric", month: "short", year: "numeric" });
  const time = (d) => words(d, { hour: "2-digit", minute: "2-digit", hour12: false });
  const apart = (d) => Math.round((new Date(d).setHours(0, 0, 0, 0) - new Date(today).setHours(0, 0, 0, 0)) / DAY);
  const near = (d) => { const n = apart(d); return n === 0 ? "Today" : n === 1 ? "Tomorrow" : n === -1 ? "Yesterday" : n > 1 && n < 7 ? words(d, { weekday: "long" }) : date(d); };
  const ago = (d) => { const n = -apart(d); return n <= 0 ? `Today, ${time(d)}` : n === 1 ? `Yesterday, ${time(d)}` : n < 31 ? `${n} days ago` : date(d); };
  const soft = (text) => text.replace(/^(Today|Yesterday|Tomorrow)/, (w) => w.toLowerCase());
  const number = (n) => new Intl.NumberFormat(app?.language || "en-GB").format(n);
  const money = (n) => new Intl.NumberFormat(app?.language || "en-GB", { style: "currency", currency: app?.currency || "EUR", maximumFractionDigits: Number.isInteger(n) ? 0 : 2 }).format(n);
  function random(seed) {
    let a = seed * 7919 + 13;
    const next = () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const int = (low, high) => low + Math.floor(next() * (high - low + 1));
    return { next, int, pick: (list) => list[int(0, list.length - 1)], chance: (share) => next() < share };
  }

  /* ---------- small parts ---------- */
  const acts = (b) => at({ "data-do": b.do, "data-open": b.open, "data-arg": b.arg, form: b.form, disabled: b.off });
  function button(b) {
    const look = `k-btn ${b.look || ""} ${b.small ? "small" : ""} ${b.wide ? "wide" : ""}`.trim().replace(/ +/g, " ");
    const inside = `${b.icon ? icon(b.icon, b.small ? 16 : 18) : ""}${b.bare ? `<span class="k-hide">${esc(b.title)}</span>` : esc(b.title)}`;
    return b.to ? `<a class="${look}" href="${esc(href(b.to))}">${inside}</a>` : `<button type="${b.form ? "submit" : "button"}" class="${look}"${acts(b)}${at({ "data-kit": b.kit })}>${inside}</button>`;
  }
  const buttons = (list) => (list || []).filter(Boolean).map((b) => (typeof b === "string" ? b : button(b))).join("");
  const badge = (text, tone = "") => `<span class="k-badge ${tone}">${esc(text)}</span>`;
  const HUES = [225, 160, 35, 285, 340, 200, 95, 15];
  function face(name, size = "", photo = "") {
    if (photo) return `<img class="k-face ${size}" src="${esc(photo)}" alt="">`;
    const sum = [...String(name)].reduce((n, c) => n + c.charCodeAt(0), 0), hue = HUES[sum % HUES.length];
    const letters = String(name).split(/[ .@_-]+/).filter(Boolean).slice(0, 2).map((w) => w[0].toUpperCase()).join("");
    return `<span class="k-face ${size}" style="color:hsl(${hue} 62% 30%);background:hsl(${hue} 66% 90%)" aria-hidden="true">${esc(letters)}</span>`;
  }
  // A drawn portrait, for a sample person who has uploaded a photo. No real face, and no internet.
  function portrait(name) {
    const r = random([...String(name)].reduce((sum, c) => (sum * 31 + c.charCodeAt(0)) % 99991, 7));
    const skin = r.pick(["#f3cfb3", "#e5b08a", "#c98d62", "#a86f47", "#7d4e30"]), hair = r.pick(["#1f1a17", "#3a2a20", "#5b3b25", "#2b2b33", "#8a5a34"]), cloth = r.pick(["#2f6f8f", "#8f4a5b", "#4b7a55", "#55508c", "#b0703a", "#39495e"]), behind = r.pick(["#d9e6ec", "#ece2d4", "#dfe8dc", "#e6dfec", "#f0dfd9"]);
    const style = r.pick(["M21 31c-1-12 5-18 11-18s12 6 11 18c-2-5-5-8-11-8s-9 3-11 8z", "M19 44c-3-20 2-32 13-32s16 12 13 32h-5c2-10 1-17-1-20-5 1-10 0-14-3-3 4-3 13-1 23z", "M21 29c0-10 4-16 11-16s12 5 11 15c-3-1-5-4-6-6-4 4-10 5-16 7z"]);
    return `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 64 64"><path fill="${behind}" d="M0 0h64v64H0z"/><path fill="${cloth}" d="M10 66c1-13 10-18 22-18s21 5 22 18z"/><path fill="${skin}" d="M27 40h10v9c0 6-10 6-10 0z"/><ellipse cx="32" cy="32" rx="10" ry="12.500" fill="${skin}"/><path fill="${hair}" d="${style}"/><g fill="none" stroke="#2a211c" stroke-width="1.300" stroke-linecap="round"><path d="M28 32v.6M36 32v.6M29 38c2 1.700 4 1.700 6 0"/></g></svg>`)}`;
  }
  const person = (name, line = "", photo = "") => `<span class="k-person">${face(name, "", photo)}<span>${esc(name)}${line ? `<small>${esc(line)}</small>` : ""}</span></span>`;
  const head = (h) => `<header class="k-head"${at({ "data-req": h.req })}><div>${h.path ? `<nav class="k-crumbs" aria-label="Where you are">${h.path.map(([title, to]) => `<a href="${esc(href(to))}">${esc(title)}</a>${icon("right", 13)}`).join("")}<span>${esc(h.title)}</span></nav>` : ""}<h1>${h.lead || ""}${esc(h.title)}${h.after || ""}</h1>${h.text ? `<p>${h.text}</p>` : ""}</div>${h.acts ? `<div class="k-acts">${buttons(h.acts)}</div>` : ""}</header>`;
  const card = (c) => `<section class="k-card ${c.size || ""} ${c.flush ? "flush" : ""}"${at({ "data-req": c.req })}>${c.title ? `<header><div><h2>${esc(c.title)}</h2>${c.text ? `<p>${esc(c.text)}</p>` : ""}</div>${buttons(c.acts)}</header>` : ""}<div class="k-in">${c.body}</div></section>`;
  const grid = (...parts) => `<div class="k-grid">${parts.join("")}</div>`;
  const stat = (s) => `<dl class="k-card k-stat ${s.size || "w3 half"}"${at({ "data-req": s.req, "data-part": "stat" })}><dt>${s.icon ? icon(s.icon, 17) : ""}${esc(s.title)}</dt><dd><b>${esc(s.value)}</b>${s.trend ? spark(s.trend) : ""}</dd><dd class="k-delta">${s.change !== undefined ? `<em class="${(s.change >= 0) === (s.good !== "down") ? "good" : "bad"}">${icon(s.change >= 0 ? "arrowUp" : "arrowDown", 13)}${s.change >= 0 ? "+" : "−"}${esc(s.show ? s.show(Math.abs(s.change)) : Math.abs(s.change))}</em>` : ""}<span>${esc(s.text || "")}</span></dd></dl>`;
  const facts = (rows) => `<dl class="k-facts">${rows.filter(Boolean).map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${v}</dd></div>`).join("")}</dl>`;
  const meter = (m) => { const share = m.of ? Math.min(100, (m.value / m.of) * 100) : 0; return `<div class="k-meter ${share >= 80 ? "warn" : ""}"><div><span>${esc(m.title)}</span><b class="k-num">${esc(m.show || `${number(m.value)} of ${number(m.of)}`)}</b></div>${m.of ? `<i style="--at:${share}%"></i>` : ""}</div>`; };
  const note = (n) => `<div class="k-note ${n.tone || ""}" role="status"${at({ "data-req": n.req })}>${icon(n.icon || (n.tone ? "warning" : "info"))}<div>${n.title ? `<b>${esc(n.title)}</b> ` : ""}${esc(n.text)}</div>${buttons(n.acts)}</div>`;
  const empty = (e) => `<div class="k-empty"${at({ "data-req": e.req })}><span class="k-pic main">${icon(e.icon || "inbox", 26)}</span><b>${esc(e.title)}</b>${e.text ? `<p>${esc(e.text)}</p>` : ""}${buttons(e.acts)}</div>`;
  const todo = (list) => `<ul class="k-todo">${list.map((t) => `<li><span class="k-pic ${t.tone || ""}">${icon(t.icon)}</span><div><b>${esc(t.title)}</b><small>${esc(t.text)}</small></div>${buttons(t.acts)}</li>`).join("")}</ul>`;
  const tabs = (t) => `<nav class="k-tabs" aria-label="${esc(t.label || "Parts of this page")}">${t.items.map((i) => `<a href="${esc(href(i.to))}"${at({ "aria-current": i.id === t.now ? "page" : undefined })}>${esc(i.title)}${i.count !== undefined ? `<i>${esc(number(i.count))}</i>` : ""}</a>`).join("")}</nav>`;
  const picked = (id, first) => ui.picks[id] ?? first;
  const pick = (p) => `<div class="k-pick" role="group" aria-label="${esc(p.label)}">${p.options.map(([value, title]) => `<button type="button" data-kit="pick" data-id="${esc(p.id)}" data-arg="${esc(value)}" aria-pressed="${picked(p.id, p.options[0][0]) === value}">${esc(title)}</button>`).join("")}</div>`;
  const toggle = (s) => `<button type="button" class="k-switch" role="switch" aria-checked="${!!s.on}" aria-label="${esc(s.label)}"${acts(s)}></button>`;
  const rows = (list) => `<div class="k-rows">${list.map((r) => `<div${at({ "data-req": r.req })}>${r.icon ? `<span class="k-pic main">${icon(r.icon)}</span>` : ""}<div class="grow"><b>${esc(r.title)}</b><p>${esc(r.text || "")}</p></div>${r.control || ""}</div>`).join("")}</div>`;
  const says = (list) => `<ul class="k-says">${list.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>`;
  const sections = (s) => `<div class="k-sections"><nav class="k-card" aria-label="${esc(s.label || "Parts of this page")}">${s.items.map((i) => `<a href="${esc(href(i.to))}"${at({ "aria-current": i.id === s.now ? "page" : undefined })}>${icon(i.icon)}${esc(i.title)}</a>`).join("")}</nav><div>${s.body}</div></div>`;
  const offers = (list) => `<div class="k-offers">${list.map((o) => `<section class="k-offer ${o.star ? "star" : ""}" data-key="${esc(o.title)}"${at({ "data-req": o.req })}>${o.star ? `<span class="k-best">${icon("star", 14)}Recommended</span>` : ""}<header><h2>${esc(o.title)}</h2>${o.menu || ""}</header><p class="k-price"><b>${esc(o.price)}</b> ${esc(o.per || "")}</p>${o.text ? `<p class="k-soft">${esc(o.text)}</p>` : ""}${o.facts ? facts(o.facts) : ""}${o.gets ? `<ul class="k-gets">${o.gets.map((g) => `<li>${icon("check", 16)}${esc(g)}</li>`).join("")}</ul>` : ""}${o.act ? button({ wide: true, ...o.act }) : ""}</section>`).join("")}</div>`;
  function menu(m) {
    defs.menus[m.id] = m;
    const open = ui.menu?.id === m.id;
    return `<button type="button" class="${m.class || (m.title ? "k-btn" : "k-round")}" data-kit="menu" data-id="${esc(m.id)}" aria-haspopup="menu" aria-expanded="${open}"${at({ "aria-label": m.label, "data-part": m.part })}>${m.html || `${m.icon || !m.title ? icon(m.icon || "more") : ""}${m.title ? esc(m.title) + icon("down", 15) : ""}`}</button>`;
  }
  // A person's photo, with the buttons to change it. A chosen picture stays in this browser.
  // With `none`, the product keeps no photos: the first letters of the name, and no buttons.
  const photo = (p) => p.none ? `<div class="k-photo" data-part="photo">${face(p.name, "xl")}<div><b>${esc(p.title || p.name)}</b>${p.text ? `<p>${esc(p.text)}</p>` : ""}</div></div>`
    : `<div class="k-photo" data-part="photo">${face(p.name, "xl", p.photo)}<div><b>${esc(p.title || "Your photo")}</b><p>${esc(p.text || "Others see it beside your name. JPG or PNG, up to 5 MB.")}</p><div class="k-acts"><label class="k-btn small">${icon("camera", 17)}${p.photo ? "Change photo" : "Upload a photo"}<input type="file" class="k-hide" accept="image/png,image/jpeg,image/webp" data-kit-photo="${esc(p.do)}"></label>${p.photo ? button({ title: "Remove", icon: "trash", small: true, look: "quiet", do: p.do, arg: "" }) : ""}</div></div></div>`;
  function upload(file, name) {
    const no = (text) => { toast(text, { icon: "warning" }); draw(); };
    if (!/^image\/(png|jpeg|webp)$/.test(file.type)) return no("This file isn't a picture. Choose a JPG or PNG.");
    if (file.size > 5e6) return no("This picture is larger than 5 MB. Choose a smaller one.");
    const reader = new FileReader(), pic = new Image();
    reader.onload = () => { pic.src = reader.result; };
    pic.onerror = () => no("This picture can't be read. Choose another one.");
    pic.onload = () => {
      const small = Object.assign(document.createElement("canvas"), { width: 256, height: 256 }), side = Math.min(pic.width, pic.height);
      small.getContext("2d").drawImage(pic, (pic.width - side) / 2, (pic.height - side) / 2, side, side, 0, 0, 256, 256);
      app.does[name](small.toDataURL("image/jpeg", 0.85)); draw();
    };
    return reader.readAsDataURL(file);
  }
  const choice = (i) => (i === "-" ? "<hr>" : i.to ? `<a role="menuitem" href="${esc(href(i.to))}">${icon(i.icon || "right")}${esc(i.title)}</a>` : `<button type="button" role="${i.on === undefined ? "menuitem" : "menuitemcheckbox"}" class="${i.danger ? "danger" : ""}"${acts(i)}${at({ "data-kit": i.kit, "data-id": i.id, "aria-checked": i.on === undefined ? undefined : String(i.on) })}>${i.on === undefined ? (i.icon ? icon(i.icon) : "") : `<span style="width:19px;color:var(--main)">${i.on ? icon("check") : ""}</span>`}${esc(i.title)}${i.count !== undefined ? `<i>${esc(number(i.count))}</i>` : ""}</button>`);

  /* ---------- a table that also holds with thousands of rows ---------- */
  const cell = (c, r) => (c.show ? c.show(r) : esc(c.value(r)));
  /* Two or three words as long as this make a table wider than the page, unless they may break. */
  const long = (html) => (/\S{41}/.test(html.replace(/<[^>]*>/g, " ")) ? " data-long" : "");
  function table(t) {
    defs.tables[t.id] = t;
    const s = (ui.tables[t.id] ??= { text: "", page: 1, size: t.size || 25, filters: {}, picked: new Set(), sort: t.sort ? { ...t.sort } : null });
    if (t.view !== s.from) Object.assign(s, { from: t.view, view: t.views?.find((v) => plain(v.title) === plain(t.view ?? ""))?.title ?? s.view, page: 1 });
    const view = t.views?.find((v) => v.title === s.view) || t.views?.[0], rows = view?.of ? t.rows.filter(view.of) : t.rows;
    const views = t.views ? `<nav class="k-views" aria-label="Views">${t.views.map((v) => { const n = v.of ? t.rows.filter(v.of).length : t.rows.length; return `<button type="button" data-kit="view" data-id="${t.id}" data-arg="${esc(v.title)}" aria-pressed="${v === view}">${esc(v.title)}<i class="${n && v.tone || ""}">${number(n)}</i></button>`; }).join("")}</nav>` : "";
    const key = (r) => String(r[t.key || "id"]);
    const asked = s.text.trim().toLowerCase();
    const fits = (r, but) => (!asked || t.search.some((f) => String(typeof f === "function" ? f(r) : r[f]).toLowerCase().includes(asked)))
      && (t.filters || []).every((f) => f.title === but || !s.filters[f.title]?.size || s.filters[f.title].has(f.of(r)));
    let found = rows.filter((r) => fits(r));
    const sort = (!s.sorted && view?.sort) || s.sort;
    const order = t.orders && (t.orders.find((o) => o.title === s.order) || t.orders[0]), down = order ? order.down : sort?.down;
    const by = order || (sort && t.columns.find((c) => c.title === sort.by));
    if (by) found = [...found].sort((a, b) => { const x = by.value(a), y = by.value(b); return (x > y ? 1 : x < y ? -1 : 0) * (down ? -1 : 1); });
    const many = ui.phone || innerWidth < 820 ? Math.min(s.size, 10) : s.size, last = Math.max(1, Math.ceil(found.length / many));
    s.page = Math.min(s.page, last);
    const shown = found.slice((s.page - 1) * many, s.page * many);
    const filters = (t.filters || []).map((f) => {
      const on = s.filters[f.title] || new Set();
      const count = (o) => rows.filter((r) => fits(r, f.title) && f.of(r) === o).length;
      const options = f.options || [...new Set(t.rows.map(f.of))].sort();
      return menu({ id: `${t.id}/${f.title}`, part: "filter", class: `k-filter ${on.size ? "on" : ""}`, html: `${icon("plus", 15)}${esc(f.title)}${on.size ? `: <b>${esc([...on].slice(0, 2).join(", "))}${on.size > 2 ? ` +${on.size - 2}` : ""}</b>` : ""}`,
        items: () => [...options.map((o) => ({ title: o, on: on.has(o), count: count(o), kit: "filter", id: t.id, arg: `${f.title}|${o}` })), ...(on.size ? ["-", { title: "Clear this filter", icon: "close", kit: "unfilter", id: t.id, arg: f.title }] : [])] });
    });
    const narrowed = asked || Object.values(s.filters).some((f) => f.size);
    const tools = s.picked.size
      ? `<div class="k-picked"><b>${number(s.picked.size)} selected</b>${(typeof t.bulk === "function" ? t.bulk(t.rows.filter((r) => s.picked.has(key(r)))) : t.bulk || []).filter(Boolean).map((b) => button({ ...b, small: true, arg: [...s.picked].join(",") })).join("")}<button type="button" class="k-btn quiet small" data-kit="unpick" data-id="${t.id}">Clear</button></div>`
      : `${t.search ? `<div class="k-search">${icon("search", 18)}<input type="search" data-kit-search="${t.id}" value="${esc(s.text)}" placeholder="${esc(t.find || "Search")}" aria-label="${esc(t.find || "Search")}"></div>` : ""}${filters.join("")}${narrowed ? `<button type="button" class="k-btn quiet small" data-kit="clear" data-id="${t.id}">Clear all</button>` : ""}${order ? `<label class="k-order"><span>Order</span><select data-kit-order="${t.id}" aria-label="Order">${t.orders.map((o) => `<option${o === order ? " selected" : ""}>${esc(o.title)}</option>`).join("")}</select></label>` : ""}`;
    const boxed = !!t.bulk;
    const titles = (t.columns || []).map((c) => { const on = sort?.by === c.title; return `<th scope="col" class="${c.right ? "right" : ""}"${at({ "aria-sort": on ? (sort.down ? "descending" : "ascending") : undefined })}>${c.still ? `<span>${esc(c.title)}</span>` : `<button type="button" data-kit="sort" data-id="${t.id}" data-arg="${esc(c.title)}">${esc(c.title)}${icon(on && !sort.down ? "arrowUp" : "arrowDown", 13)}</button>`}</th>`; });
    const lines = shown.map((r) => {
      if (t.row) return t.row(r);
      const to = t.to?.(r), id = key(r);
      const cells = t.columns.map((c, n) => { const text = String(cell(c, r)); return `<td class="${n ? "" : "first"} ${c.right ? "right k-num" : ""} ${c.off ? "off" : ""}" data-title="${esc(c.title)}"${long(text)}>${n === 0 && to ? `<a class="name" href="${esc(href(to))}">${text}</a>` : text}</td>`; });
      return `<tr data-key="${esc(id)}" class="${to || t.open ? "opens" : ""}"${at({ "data-to": to, "data-row": t.open ? `${t.open}|${id}` : undefined, "aria-selected": s.picked.has(id) ? "true" : undefined })}>${boxed ? `<td class="box"><input type="checkbox" class="k-check" data-kit="box" data-id="${t.id}" data-arg="${esc(id)}"${s.picked.has(id) ? " checked" : ""} aria-label="Select ${esc(t.name?.(r) ?? id)}"></td>` : ""}${cells.join("")}${t.acts ? `<td class="act">${menu({ id: `${t.id}#${id}`, label: `More for ${t.name?.(r) ?? id}`, items: () => t.acts(r) })}</td>` : ""}</tr>`;
    });
    const all = shown.length && shown.every((r) => s.picked.has(key(r)));
    const nums = [...new Set([1, 2, s.page - 1, s.page, s.page + 1, last - 1, last])].filter((n) => n >= 1 && n <= last && (last <= 7 || n === 1 || n === last || Math.abs(n - s.page) <= 1)).sort((a, b) => a - b);
    const jump = nums.map((n, i) => `${i && n - nums[i - 1] > 1 ? "<span>…</span>" : ""}<button type="button" data-kit="page" data-id="${t.id}" data-arg="${n}"${at({ "aria-current": n === s.page ? "page" : undefined })} aria-label="Page ${n}">${n}</button>`).join("");
    const step = (n, name, off) => `<button type="button" data-kit="page" data-id="${t.id}" data-arg="${n}" aria-label="${name}"${off ? " disabled" : ""}>${icon(n < s.page ? "left" : "right", 17)}</button>`;
    const nothing = rows.length ? empty({ icon: "search", title: "Nothing found", text: "No entry fits this search and these filters.", acts: [{ title: "Clear search and filters", kit: "clear" }] }).replace('data-kit="clear"', `data-kit="clear" data-id="${t.id}"`) : empty(t.empty || { title: "Nothing here yet" });
    return `<section class="k-table ${t.box || ""} ${t.bare ? "bare" : ""}" data-part="table" data-table="${t.id}" data-total="${t.rows.length}" data-found="${found.length}"${at({ "data-few": t.few || (t.short ? "short" : undefined), "data-req": t.req, "aria-label": t.label })}>${t.rows.length ? views : ""}${rows.length && !t.short ? `<div class="k-tools">${tools}</div>` : ""}${t.above || ""}${shown.length && t.row ? `<ul class="k-list">${lines.join("")}</ul>` : shown.length ? `<div class="k-wide"><table><thead><tr>${boxed ? `<th class="box"><input type="checkbox" class="k-check" data-kit="boxes" data-id="${t.id}"${all ? " checked" : ""} aria-label="Select all on this page"></th>` : ""}${titles.join("")}${t.acts ? '<th><span class="k-hide">Actions</span></th>' : ""}</tr></thead><tbody>${lines.join("")}</tbody></table></div>` : nothing}${shown.length && !t.short ? `<div class="k-pages ${last > 1 ? "stays" : ""}"><div><span><b class="k-num">${number((s.page - 1) * many + 1)}–${number((s.page - 1) * many + shown.length)}</b> of <b class="k-num">${number(found.length)}</b>${narrowed ? ` (${number(rows.length)} in all)` : ""}</span><label>Rows <select data-kit-size="${t.id}">${[10, 25, 50, 100].map((n) => `<option${n === s.size ? " selected" : ""}>${n}</option>`).join("")}</select></label></div>${last > 1 ? `<nav aria-label="Pages">${step(s.page - 1, "Previous page", s.page === 1)}${jump}${step(s.page + 1, "Next page", s.page === last)}</nav>` : ""}</div>` : ""}</section>`;
  }

  /* ---------- forms ---------- */
  const values = (id) => ui.forms[id]?.values || {};
  function form(f) {
    defs.forms[f.id] = f;
    const s = (ui.forms[f.id] ??= { values: { ...Object.fromEntries(f.fields.flat().map((x) => [x.name, x.type === "check" ? false : ""])), ...f.values }, wrong: {} });
    const one = (x) => {
      if (x.when && !x.when(s.values)) return "";
      const id = `${f.id}-${x.name}`, v = s.values[x.name], bad = s.wrong[x.name];
      const base = at({ id, name: x.name, "data-form": f.id, "aria-invalid": bad ? "true" : undefined, "aria-describedby": bad ? `${id}-wrong` : x.hint ? `${id}-hint` : undefined, placeholder: x.like });
      const under = `${x.hint ? `<small id="${id}-hint">${esc(val(x.hint, s.values))}</small>` : ""}${bad ? `<span class="err" id="${id}-wrong" role="alert">${esc(bad)}</span>` : ""}`;
      if (x.type === "options" || x.type === "chips") return `<fieldset class="k-field ${bad ? "wrong" : ""}" data-key="${id}"><legend>${esc(x.title)}</legend><div class="k-options ${x.type === "chips" ? "chips" : ""}">${val(x.options, s.values).map(([value, title, small, off]) => `<label><input type="radio"${off ? " disabled" : ""} name="${id}" data-form="${f.id}" data-name="${x.name}" value="${esc(value)}"${v === value ? " checked" : ""}>${esc(title)}${small ? `<small>${esc(small)}</small>` : ""}</label>`).join("")}</div>${under}</fieldset>`;
      if (x.type === "check") return `<div class="k-field ${bad ? "wrong" : ""}" data-key="${id}"><label style="display:flex;gap:10px;font-weight:450"><input type="checkbox" class="k-check" style="margin-top:2px"${base}${v ? " checked" : ""}><span>${x.title}</span></label>${under}</div>`;
      const field = x.type === "select" ? `<select${base}>${x.options.map((o) => { const [value, title] = [o].flat(); return `<option value="${esc(value)}"${v === value ? " selected" : ""}>${esc(title ?? value)}</option>`; }).join("")}</select>`
        : x.type === "long" ? `<textarea${base}>${esc(v)}</textarea>` : `<input class="k-in-text" type="${x.type || "text"}"${base} value="${esc(v)}" autocomplete="off">`;
      return `<div class="k-field ${bad ? "wrong" : ""}" data-key="${id}"><label for="${id}">${esc(x.title)}${x.free ? ' <span class="k-quiet" style="font-weight:400">(optional)</span>' : ""}</label>${x.before ? `<div class="k-with"><span>${esc(x.before)}</span>${field}</div>` : field}${under}</div>`;
    };
    return `<form class="k-form" id="${f.id}" data-kit-form="${f.id}" novalidate>${f.fields.map((x) => (Array.isArray(x) ? `<div class="two">${x.map(one).join("")}</div>` : one(x))).join("")}${f.after ? f.after(s.values) : ""}</form>`;
  }
  function submit(id) {
    const f = defs.forms[id], s = ui.forms[id];
    s.wrong = {};
    for (const x of f.fields.flat()) {
      if (x.when && !x.when(s.values)) continue;
      const v = s.values[x.name], blank = typeof v === "string" ? !v.trim() : !v;
      const wrong = blank && !x.free ? x.missing || `${x.title.replace(/<[^>]+>/g, "")} is missing.` : !blank && x.check?.(v, s.values);
      if (wrong) s.wrong[x.name] = wrong;
    }
    if (!Object.keys(s.wrong).length) { const kept = s.values; if (f.save(kept) !== false) { delete ui.forms[id]; if (ui.over?.form === id) ui.over = null; } }
    draw();
    root().querySelector('[aria-invalid="true"]')?.focus();
  }

  /* ---------- over the page ---------- */
  const show = (name, arg) => { back = document.activeElement; ui.over = { name, arg, fresh: true }; ui.menu = null; for (const id of Object.keys(ui.forms)) delete ui.forms[id]; draw(); };
  const hide = () => { ui.over = null; draw(); back?.isConnected && back.focus(); };
  const toast = (text, more = {}) => { const t = { id: Math.random(), text, ...more }; ui.toasts = [...ui.toasts.slice(-2), t]; setTimeout(() => { ui.toasts = ui.toasts.filter((x) => x !== t); draw(); }, more.undo ? 7000 : 4500); };
  function overlay() {
    if (!ui.over) return "";
    const o = app.over[ui.over.name](ui.over.arg);
    ui.over.form = o.form;
    const x = `<button type="button" class="k-round" data-kit="hide" aria-label="Close">${icon("close")}</button>`;
    const foot = o.acts || (o.form ? [{ title: "Cancel", kit: "hide" }, { title: o.save || "Save", look: o.danger ? "danger" : "main", form: o.form }] : null);
    return `<div class="k-shade" data-kit="hide"></div><div class="${o.panel ? "k-panel" : "k-dialog"}" role="dialog" aria-modal="true" aria-labelledby="k-over" tabindex="-1" data-key="${esc(ui.over.name)}"${at({ "data-req": o.req })}><header><div><h2 id="k-over">${esc(o.title)}</h2>${o.text ? `<p>${esc(o.text)}</p>` : ""}</div>${x}</header><div class="k-body">${o.body || ""}</div>${foot ? `<footer>${buttons(foot)}</footer>` : ""}</div>`;
  }
  function popped() {
    const m = ui.menu && defs.menus[ui.menu.id];
    if (!m) return "";
    const { left, right, top, bottom } = ui.menu;
    const place = Object.entries({ left, right, top, bottom }).filter(([, v]) => v !== undefined).map(([k, v]) => `${k}:${v}px`).join(";");
    return `<div class="k-menu ${m.look || ""}" role="menu" style="${place}" data-key="${esc(ui.menu.id)}">${m.head || ""}${m.body ? m.body() : val(m.items).map(choice).join("")}</div>`;
  }
  function finder() {
    if (!ui.find) return "";
    const found = who().find(ui.find.text.trim().toLowerCase()).slice(0, 8);
    return `<div class="k-shade" data-kit="unfind"></div><div class="k-dialog k-palette" role="dialog" aria-label="Search everything" data-key="find"><div class="k-search">${icon("search", 20)}<input type="search" data-kit-find value="${esc(ui.find.text)}" placeholder="${esc(who().asks || "Search everything")}" aria-label="Search everything"></div><div class="k-body" style="padding:6px"><div class="k-menu" role="menu">${found.length ? found.map((f) => `<a role="menuitem" href="${esc(href(f.to))}">${icon(f.icon || "right")}<span>${esc(f.title)}<small>${esc(f.text || "")}</small></span></a>`).join("") : `<p class="k-quiet" style="padding:18px;text-align:center">Nothing found for “${esc(ui.find.text)}”.</p>`}</div></div></div>`;
  }

  /* ---------- charts ---------- */
  const spark = (list) => { const w = 84, h = 30, max = Math.max(...list), min = Math.min(...list), y = (v) => 3 + (h - 6) * (1 - (v - min) / (max - min || 1)), p = list.map((v, i) => `${((i / (list.length - 1)) * (w - 6) + 1).toFixed(1)} ${y(v).toFixed(1)}`); return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path d="M${p.join("L")}" fill="none" stroke="var(--main)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" opacity=".55"/><circle cx="${p.at(-1).split(" ")[0]}" cy="${p.at(-1).split(" ")[1]}" r="3.5" fill="var(--main)" stroke="#fff" stroke-width="1.5"/></svg>`; };
  function chart(c) {
    defs.charts[c.id] = c;
    const flat = picked(`${c.id}/table`, false), show = c.show || number;
    const grown = `<table class="k-plain" style="width:100%;border-collapse:collapse;font-size:13.5px"><thead><tr><th style="text-align:left;padding:6px 0" class="k-quiet">${esc(c.along || "When")}</th>${c.series.map((s) => `<th style="text-align:right" class="k-quiet">${esc(s.title)}</th>`).join("")}</tr></thead><tbody>${c.labels.map((l, i) => `<tr><td style="padding:5px 0;border-top:1px solid var(--line)">${esc(l)}</td>${c.series.map((s) => `<td class="k-num" style="text-align:right;border-top:1px solid var(--line)">${esc(show(s.values[i]))}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    const legend = c.series.length > 1 ? `<div class="k-legend" style="margin-bottom:10px">${c.series.map((s, i) => `<span style="--c:var(--s${i + 1})">${esc(s.title)}</span>`).join("")}</div>` : "";
    return `<section class="k-card ${c.size || ""}" data-part="chart"${at({ "data-req": c.req })}><header><div><h2>${esc(c.title)}</h2>${c.text ? `<p>${esc(c.text)}</p>` : ""}</div>${buttons(c.acts)}<button type="button" class="k-round" data-kit="flip" data-arg="${c.id}" aria-pressed="${flat}" aria-label="${flat ? "Show as a chart" : "Show as a table"}: ${esc(c.title)}">${icon(flat ? "chart" : "table", 18)}</button></header><div class="k-in">${c.series.every((s) => s.values.every((v) => !v)) ? `<div class="k-none" style="height:${c.height || 230}px">${esc(c.none || "Nothing in this time")}</div>` : flat ? `<div style="max-height:${c.height || 230}px;overflow:auto">${grown}</div>` : `${legend}<div class="k-chart" data-own data-chart="${c.id}" style="height:${c.height || 230}px"></div>`}</div></section>`;
  }
  function split(p) {
    const sum = p.parts.reduce((n, x) => n + x.value, 0) || 1, show = p.show || number;
    return `<div class="k-split" role="img" aria-label="${esc(p.parts.map((x) => `${x.title}: ${show(x.value)}`).join(", "))}">${p.parts.map((x, i) => `<i style="--c:var(--s${i + 1});flex:${x.value} 0 0"></i>`).join("")}</div><ul class="k-parts">${p.parts.map((x, i) => `<li style="--c:var(--s${i + 1})"><span>${esc(x.title)}${x.text ? `<br><small style="width:auto;text-align:left">${esc(x.text)}</small>` : ""}</span><b>${esc(show(x.value))}</b><small>${Math.round((x.value / sum) * 100)}%</small></li>`).join("")}</ul>`;
  }
  function scale(max) { const raw = Math.max(max, 1) / 4, p = 10 ** Math.floor(Math.log10(raw)), step = Math.max([1, 2, ...(p < 10 ? [] : [2.5]), 5, 10].map((m) => m * p).find((s) => s >= raw - 1e-9), max < 8 ? 1 : 0), out = [0]; while (out.at(-1) < max || out.length < 2) out.push(out.at(-1) + step); return out; }
  function paint() {
    for (const el of root().querySelectorAll("[data-chart]")) {
      const c = defs.charts[el.dataset.chart], w = el.clientWidth, h = el.clientHeight, show = c?.short || c?.show || number;
      const mark = JSON.stringify([w, h, c?.labels, c?.series]);
      if (!c || !w || el.kitMark === mark) continue;
      el.kitMark = mark;
      const steps = scale(Math.max(...c.series.flatMap((s) => s.values))), top = steps.at(-1);
      const left = Math.max(...steps.map((s) => show(s).length)) * 6.6 + 12, low = h - 24, n = c.labels.length;
      const y = (v) => 10 + (low - 10) * (1 - v / top), bars = c.kind === "bars", slot = (w - left - 8) / (bars ? n : n - 1 || 1);
      const x = (i) => left + (bars ? slot * (i + 0.5) : slot * i), every = Math.ceil(n / Math.max(2, Math.floor((w - left) / 74)));
      const lines = steps.map((s) => `<line x1="${left}" x2="${w - 4}" y1="${y(s)}" y2="${y(s)}" class="${s ? "grid" : "base"}"/><text x="${left - 9}" y="${y(s) + 4}" text-anchor="end">${esc(show(s))}</text>`).join("");
      const under = c.labels.map((l, i) => ((n - 1 - i) % every ? "" : `<text x="${x(i)}" y="${h - 5}" text-anchor="${!bars && i === n - 1 ? "end" : "middle"}">${esc(l)}</text>`)).join("");
      const thick = Math.min(26, slot * 0.62), r = Math.min(4, thick / 2);
      const tint = (k) => (c.series.length === 1 ? "var(--main)" : `var(--s${k + 1})`);
      const marks = bars ? c.series[0].values.map((v, i) => { const t = y(v), b = y(0); return v ? `<path class="bar" d="M${x(i) - thick / 2} ${b}V${t + r}q0 ${-r} ${r} ${-r}h${thick - 2 * r}q${r} 0 ${r} ${r}V${b}z" fill="${tint(0)}" ${i === n - 1 || !c.last ? "" : 'opacity=".45"'}/>` : ""; }).join("")
        : c.series.map((s, k) => { const p = s.values.map((v, i) => `${x(i).toFixed(1)} ${y(v).toFixed(1)}`); return `${c.series.length === 1 ? `<path d="M${p.join("L")}L${x(n - 1)} ${y(0)}L${x(0)} ${y(0)}z" fill="${tint(0)}" opacity=".1"/>` : ""}<path d="M${p.join("L")}" fill="none" stroke="${tint(k)}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${x(n - 1)}" cy="${y(s.values[n - 1])}" r="4.5" fill="${tint(k)}" stroke="#fff" stroke-width="2"/>`; }).join("");
      el.innerHTML = `<svg viewBox="0 0 ${w} ${h}" height="${h}" tabindex="0" role="img" aria-label="${esc(c.title)}. Last: ${esc(c.labels[n - 1])}, ${esc(c.series.map((s) => `${s.title} ${(c.show || number)(s.values[n - 1])}`).join(", "))}">${lines}${under}${marks}<g class="hot"></g></svg><div class="k-tip" hidden></div>`;
      const svg = el.firstChild, tip = el.lastChild, hot = svg.querySelector(".hot");
      let spot = n - 1;
      const point = (i) => {
        spot = Math.max(0, Math.min(n - 1, i));
        hot.innerHTML = `${bars ? "" : `<line class="cross" x1="${x(spot)}" x2="${x(spot)}" y1="8" y2="${low}"/>`}${bars ? "" : c.series.map((s, k) => `<circle cx="${x(spot)}" cy="${y(s.values[spot])}" r="5" fill="${tint(k)}" stroke="#fff" stroke-width="2"/>`).join("")}`;
        tip.innerHTML = `<small>${esc(c.labels[spot])}</small>${c.series.map((s) => `<b>${esc((c.show || number)(s.values[spot]))}${c.series.length > 1 ? ` <small>${esc(s.title)}</small>` : ""}</b>`).join("")}`;
        tip.hidden = false;
        const wide = tip.offsetWidth, px = x(spot) + 12;
        tip.style.left = `${px + wide > w ? x(spot) - wide - 12 : px}px`; tip.style.top = `${Math.max(0, y(Math.max(...c.series.map((s) => s.values[spot]))) - 54)}px`;
      };
      const off = () => { tip.hidden = true; hot.innerHTML = ""; };
      svg.addEventListener("pointermove", (e) => { const px = e.clientX - svg.getBoundingClientRect().left; point(bars ? Math.floor((px - left) / slot) : Math.round((px - left) / slot)); });
      svg.addEventListener("pointerleave", off); svg.addEventListener("blur", off); svg.addEventListener("focus", () => svg.matches(":focus-visible") && point(spot));
      svg.addEventListener("keydown", (e) => { const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (step) { e.preventDefault(); point(spot + step); } });
    }
  }

  /* ---------- the frame ---------- */
  const account = (w) => menu({ id: "me", part: "account", class: "k-me", label: `Account of ${w.name}`, html: `${face(w.name, "", val(w.photo))}<span>${esc(w.name)}<small>${esc(w.line)}</small></span>${icon("down", 15)}`, head: `<header>${face(w.name, "", val(w.photo))}<div><b>${esc(w.name)}</b><small>${esc(w.email)}</small></div></header>`, items: () => [...(val(w.account) || []), "-", { title: "Sign out", icon: "leave", kit: "out" }] });
  const told = (w) => (val(w.news) || []).map((n) => { const key = String(n.id ?? plain(n.title)); return { ...n, key, seen: !!n.seen || ui.read.has(`${page().who}/${key}`) }; });
  const saw = (w, keys) => { if (w.saw) w.saw(keys); else for (const key of keys) ui.read.add(`${page().who}/${key}`); };
  const line = (n) => `<span class="k-pic ${n.tone || ""}">${icon(n.icon || "bell", 18)}</span><span class="k-told"><b>${esc(n.title)}</b>${n.text ? `<span>${esc(n.text)}</span>` : ""}${n.at ? `<small>${esc(ago(n.at))}</small>` : ""}</span>${n.seen ? "" : '<em><span class="k-hide">New</span></em>'}`;
  const newsRow = (n) => `<li data-key="${esc(n.id)}" class="k-news-row ${n.seen ? "" : "new"}">${n.to || n.open ? `<button type="button" data-kit="read" data-arg="${esc(n.id)}">${line(n)}</button>` : `<div>${line(n)}</div>`}</li>`;
  function newsPanel(w) {
    const all = told(w), fresh = all.filter((n) => !n.seen), show = fresh.slice(0, 6), old = all.filter((n) => n.seen).slice(0, Math.max(2, 7 - show.length));
    const group = (title, list, more = "") => (list.length ? `<div role="group" aria-label="${title}"><h3>${title}${more}</h3>${list.map((n) => `<button type="button" role="menuitem" class="k-one ${n.seen ? "" : "new"}" data-kit="read" data-arg="${esc(n.key)}">${line(n)}</button>`).join("")}</div>` : "");
    return `<header><b>Notifications</b>${fresh.length ? `<button type="button" role="menuitem" data-kit="saw">${icon("check", 16)}Mark all as read</button>` : ""}</header>`
      + (all.length ? group("New", show, ` <i>${esc(number(fresh.length))}</i>`) + (fresh.length ? "" : `<p class="k-calm">${icon("check", 18)}You have seen everything.</p>`) + group("Earlier", old) : empty({ icon: "bell", title: "Nothing yet", text: "What happens while you are away will be here." }))
      + (w.newsPage ? `<footer><a role="menuitem" href="${esc(href(w.newsPage))}">See all notifications${icon("right", 16)}</a></footer>` : "");
  }
  const side = (w, here) => `<nav class="k-side ${w.dark ? "dark" : ""} ${ui.side ? "out" : ""}" aria-label="Main menu" data-frame>${logo(w)}${w.menu.map((g) => `${g.title ? `<h2>${esc(g.title)}</h2>` : ""}${g.items.map((i) => link(i, here)).join("")}`).join("")}${w.foot && !w.site ? `<div class="k-foot">${w.foot()}</div>` : ""}</nav>`;
  const logo = (w) => `<div class="k-logo"><span class="k-mark">${app.mark}</span><div>${esc(app.name)}${w.place ? `<small>${esc(w.place)}</small>` : ""}</div></div>`;
  /* With only one page there is no menu, as in the finished product. */
  const several = (w) => w.menu.flatMap((g) => g.items).length > 1;
  const phoneTabs = (w, here) => { const list = w.menu.flatMap((g) => g.items).filter((i) => i.phone).slice(0, 5); return list.length ? `<nav class="k-tabs-phone" aria-label="Main pages" data-frame>${list.map((i) => `<a href="#${i.page}"${at({ "aria-current": i.page === here ? "page" : undefined })}>${icon(i.icon, 21)}${esc(i.phone === true ? i.title : i.phone)}</a>`).join("")}</nav>` : ""; };
  const site = (w, here, main) => `<div class="k-frame site">${side(w, here)}<div class="k-column"><div class="k-scroll" data-key="scroll"><header class="k-site" data-frame><div><button type="button" class="k-round k-only-phone" data-kit="side" aria-label="Menu" aria-expanded="${ui.side}">${icon("menu")}</button>${logo(w)}<nav aria-label="Pages">${w.menu.flatMap((g) => g.items).map((i) => `<a href="#${esc(i.page)}"${at({ "aria-current": i.page === here ? "page" : undefined })}>${esc(i.title)}</a>`).join("")}</nav>${buttons(val(w.acts))}${w.email ? account(w) : ""}</div></header>${main}${w.foot ? `<footer class="k-end" data-frame><div>${w.foot()}</div></footer>` : ""}</div></div></div>${phoneTabs(w, here)}`;
  const link = (i, here) => { const count = val(i.count); return `<a href="#${esc(i.page)}"${at({ "aria-current": i.page === here ? "page" : undefined, title: ui.slim ? i.title : undefined })}>${icon(i.icon)}<span>${esc(i.title)}</span>${count ? `<i class="${i.hot ? "hot" : ""}">${esc(number(count))}</i>` : ""}</a>`; };
  function frame() {
    const p = page(), w = who();
    // Two kinds of user can share a page under two names, and each has its own in the menu.
    const own = w.menu.some((g) => g.items.some((i) => i.page === now.name));
    const here = p.under || (own ? now.name : p.of) || now.name;
    const args = now.args.length ? now.args : p.args || [], body = p.view(args, data);
    const main = `<main class="${p.door ? "" : "k-main"}" ${p.door ? 'style="height:100%"' : ""} data-screen="${now.name}" data-key="${esc([now.name, ...now.args].join("/"))}"${at({ "data-req": p.req || (p.standard ? "standard" : undefined) })}>${body}</main>`;
    if (p.door) return main;
    if (w.site) return site(w, here, main);
    const news = w.news ? told(w).filter((n) => !n.seen) : null, hint = `${ui.slim ? "Show" : "Hide"} the menu`, menus = several(w);
    // A phone hasn't room for the name beside the search.
    const name = menus ? (w.find ? "" : `<div class="k-only-phone"><div class="k-logo"><div>${esc(app.name)}</div></div></div>`) : `<div class="${w.find ? "k-no-phone" : ""}">${logo({})}</div>`;
    const folds = menus ? `<button type="button" class="k-round k-only-phone" data-kit="side" aria-label="Menu" aria-expanded="${ui.side}">${icon("menu")}</button><button type="button" class="k-round k-no-phone" data-kit="slim" aria-label="${hint}" title="${hint} (Ctrl B)" aria-expanded="${!ui.slim}">${icon("panel")}</button>` : "";
    const top = `<header class="k-top" data-frame>${folds}${name}${w.find ? `<button type="button" class="k-find" data-kit="find">${icon("search", 17)}<span>${esc(w.asks || "Search")}</span><kbd>Ctrl K</kbd></button>` : ""}<span style="flex:1"></span>${news ? menu({ id: "news", label: `Notifications, ${news.length} new`, html: `${icon("bell", 20)}${news.length ? `<em>${news.length}</em>` : ""}`, class: "k-round", look: "k-news", items: [], body: () => newsPanel(w) }) : ""}${account(w)}</header>`;
    return `<div class="k-frame ${menus && ui.slim ? "slim" : ""}"${menus ? "" : ' style="grid-template-columns:1fr"'}>${menus ? side(w, here) : ""}<div class="k-column">${top}<div class="k-scroll" data-key="scroll">${main}</div></div></div>${menus ? phoneTabs(w, here) : ""}`;
  }
  const door = (d) => `<div class="k-door"><section><div class="k-box">${d.back ? `<a href="${esc(href(d.back[1]))}" aria-label="${esc(`${app.name}. ${d.back[0]}`)}">${logo(d)}</a>` : logo(d)}<div><h1>${esc(d.title)}</h1>${d.text ? `<p>${esc(d.text)}</p>` : ""}</div>${d.body}${d.back ? `<div><a class="k-link" href="${esc(href(d.back[1]))}">${esc(d.back[0])}</a></div>` : ""}</div></section><aside class="${d.dark ? "dark" : ""}">${d.art || ""}<h2>${esc(d.promise)}</h2><p>${esc(d.more || "")}</p></aside></div>`;
  const signIn = (s) => { const id = `in-${s.who}`; return form({ id, values: { mail: s.email || app.who[s.who].email, pass: "sample" }, fields: [{ name: "mail", title: s.title || "Email", type: s.type || "email", check: s.check || ((v) => (/.@.+\../.test(v) ? "" : "This isn't a whole email address.")) }, ...(s.code ? [] : [{ name: "pass", title: "Password", type: "password" }])], after: () => button({ title: s.code ? "Send me a code" : "Sign in", look: "main", wide: true, form: id }) + (s.links ? `<div class="k-or">${s.links.map(([title, to]) => `<a class="k-link" href="${esc(href(to))}">${esc(title)}</a>`).join("")}</div>` : "") + (s.note ? `<p class="k-legal">${s.note}</p>` : ""), save: () => { if (s.code) go(s.code); else enter(s.who); } }); };
  const enter = (id) => { ui.out.delete(id); go(app.who[id].home); };
  function bar() {
    const mine = page().who;
    const people = Object.entries(app.who).map(([id, w]) => `<button type="button" data-kit="who" data-arg="${id}" aria-pressed="${id === mine}">${esc(w.title)}</button>`).join("");
    const listed = Object.entries(app.pages).filter(([, p]) => p.who === mine).map(([id, p]) => `<option value="${id}"${id === now.name ? " selected" : ""}>${esc(p.title)}</option>`).join("");
    const tries = (app.tries || []).filter((t) => t.who === mine);
    return `<div class="k-bar" data-frame><b>Prototype</b><span class="k-far">Sample data, nothing is saved</span><span class="k-hide">Sample data</span><div class="k-seg" role="group" aria-label="View as">${people}</div><span class="k-gap"></span>${tries.length ? `<label><span>Try</span><select data-kit-try aria-label="Try what happens when"><option value="">what happens when …</option>${tries.map((t, i) => `<option value="${i}">${esc(t.title)}</option>`).join("")}</select></label>` : ""}<label><span>Page</span><select data-kit-page aria-label="Page">${listed}</select></label><div class="k-seg k-far" role="group" aria-label="Size"><button type="button" data-kit="size" data-arg="" aria-pressed="${!ui.phone}">Laptop</button><button type="button" data-kit="size" data-arg="phone" aria-pressed="${ui.phone}">Phone</button></div></div>`;
  }

  /* ---------- drawing: only what changed is touched, so fields keep their focus ---------- */
  function morph(a, b) {
    if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName || a.dataset?.key !== b.dataset?.key) return a.replaceWith(b);
    if (a.nodeType !== 1) { if (a.data !== b.data) a.data = b.data; return undefined; }
    const field = /^(INPUT|TEXTAREA|SELECT)$/.test(a.nodeName);
    for (const { name } of [...a.attributes]) if (!b.hasAttribute(name)) { a.removeAttribute(name); if (name === "checked") a.checked = false; }
    for (const { name, value } of [...b.attributes]) if (a.getAttribute(name) !== value) { a.setAttribute(name, value); if (field && name === "value" && a.value !== value) a.value = value; if (name === "checked") a.checked = true; }
    if (field && (a.dataset.kit || a.dataset.form) && /checkbox|radio/.test(a.type)) a.checked = b.hasAttribute("checked");
    if (a.hasAttribute("data-own")) return undefined;
    if (a.nodeName === "TEXTAREA") { if (a.defaultValue !== b.defaultValue) { a.defaultValue = b.defaultValue; if (a.value !== b.value) a.value = b.value; } return undefined; }
    const keyed = new Map([...a.children].filter((c) => c.dataset.key).map((c) => [c.dataset.key, c]));
    let spot = a.firstChild;
    for (const n of [...b.childNodes]) {
      const key = n.dataset?.key;
      let same = key ? keyed.get(key) : spot;
      while (!key && same?.dataset?.key) same = same.nextSibling;
      if (!same) { a.insertBefore(n, spot); continue; }
      if (same === spot) spot = spot.nextSibling; else a.insertBefore(same, spot);
      morph(same, n);
    }
    while (spot) { const next = spot.nextSibling; spot.remove(); spot = next; }
    if (a.nodeName === "SELECT") { const on = [...b.options].findIndex((o) => o.hasAttribute("selected")); if (a.selectedIndex !== Math.max(on, 0)) a.selectedIndex = Math.max(on, 0); }
    return undefined;
  }
  function draw() {
    const next = document.createElement("div");
    next.id = "kit";
    const inside = frame();
    next.innerHTML = `${bar()}<div class="k-stage ${ui.phone && innerWidth >= 820 ? "phone" : ""}"><div class="k-app">${inside}<div class="k-layer" ${ui.over || ui.menu || ui.find ? 'style="pointer-events:auto"' : ""}>${overlay()}${finder()}${ui.menu ? '<div class="k-catch" data-kit="unmenu" style="position:absolute;inset:0"></div>' : ""}${popped()}<div class="k-toasts" role="status">${ui.toasts.map((t) => `<div class="k-toast" data-key="t${t.id}">${icon(t.icon || "check")}<span>${esc(t.text)}</span>${t.undo ? `<button type="button" data-kit="undo" data-arg="${t.id}">Undo</button>` : ""}</div>`).join("")}</div></div></div></div>`;
    morph(root(), next);
    // Setting the same title again would look like a reaction to a dead button.
    const title = `${page().title} · ${app.name}`;
    if (document.title !== title) document.title = title;
    const where = [now.name, ...now.args].join("/");
    if (painted !== where) { painted = where; root().querySelector(".k-scroll")?.scrollTo(0, 0); }
    if (ui.over?.fresh) { ui.over.fresh = false; const d = root().querySelector(".k-dialog, .k-panel"); (d.querySelector(".k-body input, .k-body textarea, .k-body select") || d).focus(); }
    if (ui.find?.fresh) { ui.find.fresh = false; root().querySelector("[data-kit-find]").focus(); }
    if (ui.menu?.fresh) { ui.menu.fresh = false; root().querySelector(".k-menu [role^=menuitem]")?.focus(); }
    paint();
  }

  /* ---------- where the person is ---------- */
  function read(first) {
    const [name, ...args] = decodeURIComponent(location.hash.slice(1)).split(/--|\//);
    const wanted = app.pages[name] ? name : app.start, p = app.pages[wanted], was = app.pages[now.name];
    if (ui.out.has(p.who) && !p.door && !first) { now = { name: app.who[p.who].door, args: [] }; return draw(); }
    if (!data || p.prepare || (was?.prepare && wanted !== now.name)) { data = app.data(); api.data = data; ui.read.clear(); p.prepare?.(data); }
    now = { name: wanted, args };
    ui.menu = ui.find = null; ui.over = null; ui.side = false;
    draw();
    if (p.opens) show(...p.opens);
    return undefined;
  }
  const own = {
    hide, unmenu: () => { ui.menu = null; }, unfind: () => { ui.find = null; }, find: () => { ui.find = { text: "", fresh: true }; }, side: () => { ui.side = !ui.side; }, slim: () => { ui.slim = !ui.slim; },
    saw: () => { saw(who(), told(who()).filter((n) => !n.seen).map((n) => n.key)); },
    read: (a) => { const n = told(who()).find((x) => x.key === a); saw(who(), [a]); if (n.to) go(n.to); else if (n.open) show(n.open, n.arg); },
    size: (a) => { ui.phone = a === "phone"; }, who: (a) => { ui.out.delete(a); go(app.who[a].door || app.who[a].home); },
    out: () => { ui.out.add(page().who); toast("You are signed out"); go(who().door); },
    undo: (a) => { const t = ui.toasts.find((x) => String(x.id) === a); t?.undo(); ui.toasts = ui.toasts.filter((x) => x !== t); },
    pick: (a, id) => { ui.picks[id] = a; }, flip: (a) => { ui.picks[`${a}/table`] = !ui.picks[`${a}/table`]; },
    sort: (a, id) => { const s = ui.tables[id]; s.sort = { by: a, down: s.sort?.by === a ? !s.sort.down : typeof defs.tables[id].columns.find((c) => c.title === a).value(defs.tables[id].rows[0]) !== "string" }; s.sorted = true; s.page = 1; },
    page: (a, id) => { ui.tables[id].page = Number(a); root().querySelector(".k-scroll")?.scrollTo(0, 0); },
    view: (a, id) => { Object.assign(ui.tables[id], { view: a, page: 1, sorted: false }); ui.tables[id].picked.clear(); },
    filter: (a, id) => { const [f, o] = a.split("|"), s = ui.tables[id], on = (s.filters[f] ??= new Set()); if (!on.delete(o)) on.add(o); s.page = 1; },
    unfilter: (a, id) => { ui.tables[id].filters[a] = new Set(); ui.menu = null; }, clear: (_, id) => { Object.assign(ui.tables[id], { text: "", filters: {}, page: 1 }); },
    box: (a, id) => { const s = ui.tables[id].picked; if (!s.delete(a)) s.add(a); }, unpick: (_, id) => { ui.tables[id].picked.clear(); },
    boxes: (_, id, el) => { const s = ui.tables[id].picked; for (const b of el.closest("table").querySelectorAll('tbody [data-kit="box"]')) if (el.checked) s.add(b.dataset.arg); else s.delete(b.dataset.arg); },
    menu: (_, id, el, e) => {
      if (ui.menu?.id === id) { ui.menu = null; return; }
      const b = el.getBoundingClientRect(), a = root().querySelector(".k-app").getBoundingClientRect(), low = a.bottom - b.bottom, m = { id, fresh: !e.detail };
      if (b.left - a.left > a.width / 2) m.right = Math.max(6, a.right - b.right); else m.left = Math.max(6, b.left - a.left);
      if (low < 300 && b.top - a.top > low) m.bottom = a.bottom - b.top + 5; else m.top = b.bottom - a.top + 5;
      ui.menu = m;
    },
  };
  function listen() {
    document.addEventListener("click", (e) => {
      const el = e.target.closest("[data-kit], [data-do], [data-open], a[href^='#'], input, label, select, tr.opens, .k-menu, .k-dialog, .k-panel, .k-chart");
      if (!el || el.disabled) return;
      if (el.dataset.kit) { own[el.dataset.kit]?.(el.dataset.arg, el.dataset.id, el, e); if (el.dataset.kit !== "out" && el.dataset.kit !== "who") draw(); return; }
      if (el.dataset.do) { ui.menu = null; app.does[el.dataset.do](el.dataset.arg, el, e); draw(); return; }
      if (el.dataset.open) { show(el.dataset.open, el.dataset.arg); return; }
      if (el.matches("a[href^='#']")) { e.preventDefault(); go(el.getAttribute("href").slice(1)); return; }
      if (el.matches("tr.opens") && !String(getSelection())) { if (el.dataset.row) show(...el.dataset.row.split("|")); else go(el.dataset.to); }
    });
    document.addEventListener("input", (e) => {
      const el = e.target, d = el.dataset;
      if (d.kitSearch) Object.assign(ui.tables[d.kitSearch], { text: el.value, page: 1 }); else if ("kitFind" in d) ui.find.text = el.value;
      else if (d.form) { const s = ui.forms[d.form], name = d.name || el.name; s.values[name] = el.type === "checkbox" ? el.checked : el.value; delete s.wrong[name]; } else return;
      draw();
    });
    document.addEventListener("change", (e) => {
      const el = e.target, d = el.dataset;
      if (d.kitPhoto) { const file = el.files[0]; el.value = ""; if (file) upload(file, d.kitPhoto); return; }
      if (d.kitSize) { Object.assign(ui.tables[d.kitSize], { size: Number(el.value), page: 1 }); draw(); }
      if (d.kitOrder) { Object.assign(ui.tables[d.kitOrder], { order: el.value, page: 1 }); draw(); }
      if ("kitPage" in d) { ui.out.delete(page().who); go(el.value); } if ("kitTry" in d && el.value) { const t = app.tries.filter((x) => x.who === page().who)[el.value]; el.value = ""; if (t.to) go(t.to); t.do?.(data); draw(); }
    });
    // The factory's viewer lets no page send a form, and then the browser drops the event too.
    // So a click or Enter gives the event itself, and nothing is ever sent.
    document.addEventListener("click", (e) => {
      const button = e.target.closest?.("button[type=submit]"), form = button?.form;
      if (!form || button.disabled) return;
      e.preventDefault();
      if (form.noValidate || form.reportValidity()) form.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
    });
    document.addEventListener("submit", (e) => { const id = e.target.dataset.kitForm; if (id) { e.preventDefault(); submit(id); } });
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k" && who().find && !page().door) { e.preventDefault(); ui.find = { text: "", fresh: true }; draw(); }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "b" && !page().door && !who().site && several(who())) { e.preventDefault(); ui.slim = !ui.slim; draw(); }
      if (e.key === "Escape") { if (ui.menu) { const { id } = ui.menu; ui.menu = null; draw(); root().querySelector(`[data-kit="menu"][data-id="${CSS.escape(id)}"]`)?.focus(); } else if (ui.find) { ui.find = null; draw(); } else if (ui.over) hide(); }
      const list = [...root().querySelectorAll(".k-menu [role^=menuitem]")], i = list.indexOf(document.activeElement);
      if (list.length && /^Arrow(Down|Up)$/.test(e.key)) { e.preventDefault(); list[(i + (e.key === "ArrowDown" ? 1 : -1) + list.length) % list.length].focus(); }
      if (e.key === "Enter" && ui.find && "kitFind" in e.target.dataset) list[0]?.click();
      const over = root().querySelector(".k-dialog, .k-panel");
      if (e.key === "Tab" && over) { const f = [...over.querySelectorAll("a[href], button, input, select, textarea")].filter((x) => !x.disabled && x.offsetParent), end = e.shiftKey ? f[0] : f.at(-1); if (document.activeElement === end) { e.preventDefault(); (e.shiftKey ? f.at(-1) : f[0]).focus(); } }
    });
    addEventListener("hashchange", () => { if (location.hash !== seen) { seen = location.hash; read(); } }); let small = innerWidth < 820; addEventListener("resize", () => { if (small === innerWidth < 820) paint(); else { small = !small; draw(); } });
  }
  function start(settings) {
    app = settings;
    today = new Date(app.today || Date.now());
    ui.phone = !!app.phone;
    for (const [id, p] of Object.entries(app.pages)) if (p.of) app.pages[id] = { ...app.pages[p.of], prepare: undefined, opens: undefined, ...p };
    document.documentElement.style.setProperty("--main", app.colour || "#3358e0");
    const list = document.createElement("script");
    list.type = "application/json"; list.id = "screens";
    list.textContent = JSON.stringify({ screens: Object.entries(app.pages).map(([id, p]) => ({ id, title: p.title, role: app.who[p.who].role, ...(p.door && { door: true }), ...(app.who[p.who].home === id && { home: true }) })), paths: app.paths || [] });
    document.body.append(list, Object.assign(document.createElement("div"), { id: "kit" }));
    listen(); read(true);
  }
  const api = { app: start, go, href, door, signIn, enter, says, sections, offers, show, hide, toast, draw, icon, esc, button, buttons, badge, face, person, portrait, photo, newsRow, head, card, grid, stat, facts, meter, note, empty, todo, tabs, pick, picked, toggle, rows, menu, table, form, values, chart, split, spark, day, date, time, near, ago, soft, apart, number, money, random, data: null, ui };
  return api;
})();
