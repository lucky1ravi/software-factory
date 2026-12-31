/* What a person with an account sees: own tasks, shared tasks, plan, reminders and profile. */
const taskOf = (id) => D().tasks.find((t) => t.id === id);
const isLate = (t) => !t.done && !t.archived && !!t.due && (t.timed ? t.due < new Date() : kit.apart(t.due) < 0);
const isToday = (t) => !t.done && !t.archived && !!t.due && !isLate(t) && kit.apart(t.due) === 0;
const dueText = (t) => (t.timed ? exact(t.due) : date(t.due));
const myShare = (t) => t.people.find((p) => p.user === D().me);
const sharedAt = (t) => +(myShare(t)?.at || t.made);
const sharedWith = (d) => d.tasks.filter((t) => t.people.some((p) => p.user === d.me));
const rights = (t) => { const own = t.owner === D().me && !t.archived, mode = t.archived ? "" : myShare(t)?.mode; return { own, tick: own || mode === "Update" || mode === "Edit", edit: own || mode === "Edit" }; };
const wording = (v) => (v.trim().length > 200 ? `This has ${v.trim().length} characters. A task can have 200.` : "");
const taskPage = (t) => `${t.owner === D().me ? "task" : "shared-task"}/${t.id}`;

/* A change to a task works without internet too. It's then kept on the device, and the message says so. */
function changed(text, undo) {
  const d = D();
  if (d.offline) d.wait.push(undo);
  kit.toast(d.offline ? `${text}. Kept on this device until the internet is back` : text, { undo: () => { undo(); d.wait = d.wait.filter((x) => x !== undo); } });
}
const fails = () => { const d = D(); if (!d.failSave) return false; d.failSave = false; kit.toast("Not saved: the app didn't answer. Nothing already saved was erased. Try again.", { icon: "warning" }); return true; };
const keep = (t, names) => { const was = Object.fromEntries([...names, "waiting", "online"].map((n) => [n, t[n]])); return () => Object.assign(t, was); };
/* While a change waits, `online` holds what was last saved: a reminder goes by that until the connection is back. */
const waits = (t) => { const off = D().offline; return { waiting: off, online: off ? t.online || { done: t.done, remind: t.remind } : null }; };

/* ---------- what is told at the top of a page ---------- */
/* The most urgent comes first. On a laptop all messages lie in one block. On a phone only the first one shows, in two lines at most,
   with "1 more" for the rest, so that the list stays in sight. There the question about this device comes before a notice, because without
   an answer the phone gets no reminder. It waits only while something else needs an answer. A notice is for those who had an account when it was sent. */
let tellNow = [];
function tells(d, offlineText, first) {
  const notice = d.notices.find((n) => n.at > d.me.since && !d.closed.includes(n.id)), askNow = !first && !d.offline && !d.refused.length && d.permit === "ask" && offered("Notification") && d.me.ways.Notification;
  const unsent = d.wait.length ? ` ${many(d.wait.length, "change waits", "changes wait")} to be sent.` : "", shut = { icon: "close", bare: true, look: "quiet", small: true };
  const ask = askNow && { icon: "bell", req: "REQ-21", title: "Get reminders on this device.", text: "You hear its usual sound.", short: ["Get reminders here?", ""], acts: [{ title: "Allow notifications", small: true, look: "main", open: "permit" }] };
  const news = notice && { tone: "slim", icon: "horn", req: "REQ-51", title: "Notice.", text: notice.text, short: ["", cut(notice.text, 66)], cutOff: notice.text.length > 66, acts: [{ title: "Close notice", ...shut, do: "closeNotice", arg: notice.id }] };
  tellNow = [
    ...d.refused.map((x, i) => { const act = { title: "Got it", do: "gotIt", arg: String(i) }; return { tone: "warn", req: x.req || "REQ-30", title: x.title, text: x.text, short: x.short || [x.title, ""], acts: [{ ...act, small: true }], quick: [{ ...act, ...shut }] }; }),
    first,
    d.offline && { tone: "warn", req: "REQ-29", title: "You're offline.", text: offlineText + unsent, short: ["You're offline.", `Sharing needs internet.${unsent}`] },
    ...(small() ? [ask, news] : [news, ask]),
  ].filter(Boolean);
  if (!tellNow.length) return "";
  return `<div class="tells">${small() ? tellShort(tellNow[0], tellNow.length - 1) : tellNow.map(tell).join("")}</div>`;
}
const tellShort = (n, rest) => `<div class="tell brief ${n.tone || ""} ${n.under ? "under" : ""}" role="status" data-req="${n.req}">${kit.icon(n.icon || "warning")}<p>${n.short[0] ? `<b>${esc(n.short[0])}</b> ` : ""}${esc(n.short[1])}${rest || n.cutOff ? ` <button type="button" class="k-link tell-more" data-open="tellAll">${rest ? `${rest} more` : "Read it all"}</button>` : ""}</p>${n.acts ? `<div class="k-acts">${kit.buttons(n.quick || n.acts)}</div>` : ""}</div>`;

/* ---------- filters on a phone, and several tasks at once ---------- */
const lists = {}, MARK = "<!--here-->";
/* What a list shows with its view, search and filters: counted as the kit does it. */
function foundIn(t) {
  const s = kit.ui.tables[t.id], view = t.views.find((v) => v.title === s.view) || t.views[0], asked = s.text.trim().toLowerCase(), inView = view.of ? t.rows.filter(view.of) : t.rows;
  return { inView, found: inView.filter((r) => (!asked || t.search.some((f) => String(typeof f === "function" ? f(r) : r[f]).toLowerCase().includes(asked))) && t.filters.every((f) => !s.filters[f.title]?.size || s.filters[f.title].has(f.of(r)))) };
}
function sheet(id) {
  const { t } = lists[id], s = kit.ui.tables[id], { inView, found } = foundIn(t), order = s.order || t.orders[0].title;
  const chip = (title, on, more, count) => `<button type="button" role="menuitemcheckbox" class="chip" aria-checked="${on}" ${more}>${on ? kit.icon("check", 15) : ""}${esc(title)}${count === undefined ? "" : `<i>${number(count)}</i>`}</button>`;
  return t.filters.map((f) => `<h3>${esc(f.title)}</h3><div class="chips">${(f.options || [...new Set(t.rows.map(f.of))].sort()).map((o) => chip(o, !!s.filters[f.title]?.has(o), `data-kit="filter" data-id="${id}" data-arg="${esc(`${f.title}|${o}`)}"`, inView.filter((r) => f.of(r) === o).length)).join("")}</div>`).join("")
    + `<h3>Order</h3><div class="chips">${t.orders.map((o) => chip(o.title, o.title === order, `data-do="orderBy" data-arg="${esc(`${id}|${o.title}`)}"`)).join("")}</div><footer><button type="button" class="k-btn" data-do="noFilter" data-arg="${id}">Clear all</button><button type="button" class="k-btn main" data-kit="unmenu">Show ${many(found.length, "task", "tasks")}</button></footer>`;
}
function filterButton(t) {
  const s = kit.ui.tables[t.id], n = Object.values(s.filters).filter((f) => f.size).length + (s.order && s.order !== t.orders[0].title ? 1 : 0);
  return kit.menu({ id: `${t.id}/all`, part: "filter", class: `k-filter all ${n ? "on" : ""}`, label: n ? `Filter, ${n} set` : "Filter", look: "sheet", html: `${kit.icon("sliders", 16)}Filter${n ? ` <b>${n}</b>` : ""}`, head: "<header><b>Filter and order</b></header>", items: [], body: () => sheet(t.id) });
}
const chosen = () => D().tasks.filter((t) => D().picks.has(t.id));
const stopPicking = () => { const d = D(); d.picking = ""; d.picks.clear(); };
/* The bar while tasks are being selected. It stays in sight on a long list. */
function pickBar(id, shown) {
  const d = D(), list = chosen(), n = list.length, can = list.filter((t) => rights(t).tick), all = shown.length > 0 && shown.every((x) => d.picks.has(x));
  const pic = (name) => (small() ? "" : name), tick = { title: "Tick", icon: pic("check"), small: true, do: "tickMany", arg: "yes", off: !can.some((t) => !t.done) };
  return `<div class="pick-bar"><button type="button" class="pick-all" role="checkbox" aria-checked="${all}" data-do="chooseAll" data-arg="${id}"><span class="dot">${all ? kit.icon("check", 14) : ""}</span>Select all on this page</button>${button({ title: "Cancel", small: true, look: "quiet", do: "stopPicking" })}<div class="pick-acts"><b role="status">${number(n)} selected</b>${kit.buttons(id === "mine"
    ? [tick, { title: "Untick", small: true, do: "tickMany", arg: "no", off: !can.some((t) => t.done) }, { title: "Delete", icon: pic("trash"), small: true, open: "removeMany", off: !n }]
    : [tick, { title: "Remove from my list", icon: pic("leave"), small: true, open: "leaveMany", off: !n }])}${can.length < n ? `<small>You can tick ${can.length ? `only ${number(can.length)} of them` : "none of them"}.</small>` : ""}</div></div>`;
}
/* The kit's list with "Select". On a phone, search, "Filter" and "Select" share one row. */
function taskTable(t) {
  const d = D(), picking = d.picking === t.id, shown = [], view = kit.ui.tables[t.id]?.view || "";
  if (picking && d.pickView !== view) { d.pickView = view; d.picks.clear(); }
  if (picking) for (const id of [...d.picks]) if (!t.rows.some((x) => x.id === id)) d.picks.delete(id);
  const html = kit.table({ ...t, above: MARK, row: (x) => { shown.push(x.id); return taskRow(x, picking); } });
  lists[t.id] = { t, shown };
  const from = html.indexOf('<div class="k-tools">'), to = html.indexOf(`</div>${MARK}`);
  if (from < 0 || to < 0) return html.replace(MARK, "");
  let tools = html.slice(from, to);
  if (small()) tools = tools.replace(/<button type="button" class="k-filter[^>]*>.*?<\/button>/gs, "").replace(/<button[^>]*data-kit="clear"[^>]*>.*?<\/button>/gs, "").replace("k-tools", "k-tools one-row") + filterButton(t);
  if (!picking) tools += button({ title: "Select", look: "select", do: "startPicking", arg: t.id });
  return `${html.slice(0, from)}${tools}</div>${picking ? pickBar(t.id, shown) : ""}${html.slice(to + 6 + MARK.length)}`;
}

/* ---------- the lists ---------- */
const tickBox = (t, big = "") => `<button type="button" class="tick ${big}" role="checkbox" aria-checked="${t.done}" aria-label="${t.done ? "Untick" : "Tick"} ${esc(t.text)}" data-do="tick" data-arg="${t.id}"${rights(t).tick ? "" : " disabled"}>${t.done ? kit.icon("check", big ? 20 : 15) : ""}</button>`;
const faces = (t) => `<span class="k-faces">${t.people.slice(0, 3).map((p) => kit.face(p.user.name, "s", p.user.photo)).join("")}</span>`;
const ACCESS = { "View only": "eye", Update: "check", Edit: "edit" };
/* In a list it is a fact, not something to press: plain words without a sign. */
const access = (mode) => `<span class="bit">${{ "View only": "View only", Update: "You can update", Edit: "You can edit" }[mode]}</span>`;
function taskRow(t, picking) {
  const own = t.owner === D().me, can = rights(t), owner = t.owner;
  const line = [
    picking && t.done && !t.archived && badge("Done", "good"), t.due && `<span class="bit">${kit.icon("calendar", 15)}${dueText(t)}</span>`, isLate(t) && badge("Overdue", "bad"), isToday(t) && badge("Today", "warn"),
    t.archived && badge("Archived"),
    t.remind && t.remind > new Date() && !t.done && !t.archived && `<span class="bit">${kit.icon("bell", 15)}${small() ? dayTime(t.remind) : exact(t.remind)}</span>`,
    !own && !t.archived && access(myShare(t).mode),
    own && t.people.length && `<span class="bit">${faces(t)}Shared with ${t.people.length}</span>`, t.waiting && `<span class="bit">${kit.icon("clock", 15)}Waits to be sent</span>`,
  ].filter(Boolean).join("");
  const from = own ? "" : `${kit.face(owner ? owner.name : "Deleted account", "s", owner?.photo)}<span class="from-name">${esc(owner ? owner.name : "Deleted account")}</span>${owner ? `<span class="mail">${mailHtml(owner.email)}</span>` : ""}`;
  const what = `<span class="task-what"><b>${esc(t.text)}</b>${line ? `<span class="task-line">${line}</span>` : ""}</span>`, look = `task ${t.done ? "done" : ""} ${own ? "" : "theirs"}`;
  // While selecting, the box for "done" is gone: the whole row selects, with a round mark.
  if (picking) { const on = D().picks.has(t.id); return `<li class="${look} pick ${on ? "on" : ""}" data-key="${t.id}"><button type="button" class="choose" role="checkbox" aria-checked="${on}" aria-label="Select ${esc(t.text)}" data-do="choose" data-arg="${t.id}"><span class="dot">${on ? kit.icon("check", 14) : ""}</span><span class="task-in">${what}</span>${from ? `<span class="from">${from}</span>` : ""}</button></li>`; }
  const items = () => [{ title: "Open", icon: "right", to: taskPage(t) }, can.edit && { title: "Edit", icon: "edit", open: "edit", arg: t.id }, can.own && { title: D().offline ? "Share (needs internet)" : "Share", icon: "addPerson", open: "share", arg: t.id, off: D().offline }, "-", can.own ? { title: "Delete", icon: "trash", danger: true, open: "remove", arg: t.id } : { title: "Remove from my list", icon: "leave", danger: true, open: "leaveTask", arg: t.id }].filter(Boolean);
  return `<li class="${look}" data-key="${t.id}">${tickBox(t)}<a class="task-in" href="${kit.href(taskPage(t))}">${what}</a>${from ? `<a class="from" href="${kit.href(taskPage(t))}">${from}</a>` : ""}${kit.menu({ id: `task-${t.id}`, label: `More for ${t.text}`, items })}</li>`;
}
const dueGroup = (t) => { if (!t.due) return "No date"; const n = kit.apart(t.due); return isLate(t) ? "Overdue" : n < 0 ? "Earlier" : n === 0 ? "Today" : n < 8 ? "Next 7 days" : "Later"; };
const DUE = ["Overdue", "Today", "Next 7 days", "Later", "Earlier", "No date"];
const ORDERS = [{ title: "Newest first", value: (t) => +t.made, down: true }, { title: "Due first", value: (t) => (t.due && !t.done ? +t.due : Infinity) }, { title: "A to Z", value: (t) => t.text.toLowerCase() }];
const unread = (d, title) => kit.head({ title }) + kit.card({ req: "REQ-31", body: kit.empty({ icon: "warning", title: "Your tasks couldn't be read", text: "The app didn't answer. Nothing that was saved has been erased. Your tasks show here again as soon as they can be read.", acts: [{ title: "Try again", look: "main", icon: "again", do: "readAgain" }] }) });

function addForm(d) {
  const full = () => { const most = limitsOf(d.me).tasks, have = mineOf(d).length; return most !== null && have >= most ? `Your plan ${planName(d.me)} holds ${most} tasks, and you have ${have}. Delete one, or choose a bigger plan.` : ""; };
  return `<section class="quick" data-req="REQ-6">${kit.form({ id: "add", values: { text: d.draft }, fields: [
    { name: "text", title: "New task", like: small() ? "Add a new task" : "What do you have to do?", missing: "Type what you have to do first.", check: (v) => wording(v) || full() || (d.failSave ? ((d.failSave = false), "Not saved: the app didn't answer. Your text is still here. Try again.") : "") }, { name: "due", title: "Due date", type: "date", free: true, when: () => !small() || d.adding }],
  // On a phone it is one line with "+". The due date comes only when the person is in the box, and stays until the task is added.
  after: () => button({ title: "Add task", icon: "plus", bare: small(), look: "main", form: "add" }) + (small() && d.adding ? button({ title: "Cancel", look: "quiet", do: "addCancel" }) : ""),
  save: (v) => {
    const t = { id: `t${++d.last}x`, owner: d.me, text: v.text.trim(), made: new Date(), due: v.due ? new Date(`${v.due}T12:00`) : null, timed: false, remind: null, done: false, doneAt: null, people: [], archived: null };
    Object.assign(t, waits(t));
    d.adding = document.activeElement?.id === "add-text"; stopPicking();
    d.tasks.unshift(t); d.draft = ""; d.refused = d.refused.filter((x) => x.req !== "REQ-31"); log(d.me, "Task added", "Tasks");
    if (kit.ui.tables.mine) Object.assign(kit.ui.tables.mine, { page: 1, text: "", filters: {}, view: "All", order: "Newest first" });
    changed("Task added", () => { d.tasks = d.tasks.filter((x) => x !== t); });
  } })}</section>`;
}
/* A shared task among one's own: whose it is, with the email on a line of its own, because two people can have the same name. */
const soonFrom = (t) => (t.owner === D().me ? "" : `<span class="soon-from">${kit.face(t.owner?.name || "Deleted account", "s", t.owner?.photo)}<span>${esc(t.owner?.name || "Deleted account")}</span>${t.owner ? `<span class="mail">${mailHtml(t.owner.email)}</span>` : ""}</span>`);
const soonItem = (t, most) => `<li><a href="${kit.href(taskPage(t))}"><b>${esc(cut(t.text, most))}</b><small>${near(t.due)}${t.timed ? `, ${time(t.due)}` : ""}</small>${soonFrom(t)}</a></li>`;
function comingUp(d) {
  const list = [...mineOf(d), ...sharedWith(d)].filter((t) => t.due && !t.done && !t.archived && !isLate(t)).sort((a, b) => a.due - b.due).slice(0, 5);
  return kit.card({ title: "Coming up", text: "Yours and shared with you", body: list.length ? `<ul class="soon">${list.map((t) => soonItem(t, 60)).join("")}</ul>` : '<p class="k-quiet">No task has a date in the next days.</p>' });
}
/* Below one task: the next ones with a date, so that nobody has to go back to the list first. */
function nextOnes(d, now) {
  const list = [...mineOf(d), ...sharedWith(d)].filter((t) => t !== now && t.due && !t.done && !t.archived && !isLate(t)).sort((a, b) => a.due - b.due).slice(0, 5);
  return list.length ? kit.card({ size: "w12", title: "Also coming up", text: "Your other tasks with a date, yours and shared with you", body: `<ul class="soon wide">${list.map((t) => soonItem(t, 90)).join("")}</ul>` }) : "";
}
function planMeter(d) {
  const most = limitsOf(d.me).tasks, have = mineOf(d).length;
  return kit.card({ title: `Your plan: ${planName(d.me)}`, req: "REQ-41", body: most === null ? `<p class="k-soft">${many(have, "task", "tasks")} so far. This plan has no limit.</p>` : kit.meter({ title: "Tasks of your own", value: have, of: most }) + (have >= most ? '<p class="k-soft gap">All stay, but you can\'t add more until you are under the limit.</p>' : ""), acts: [{ title: "See plans", small: true, to: "plan" }] });
}
const OFF_TASKS = "Sharing needs internet. You can go on adding, ticking, changing and deleting tasks.";
function tasksPage([view], d) {
  if (d.broken) return unread(d, "My tasks");
  const rows = mineOf(d), open = rows.filter((t) => !t.done).length, late = rows.filter(isLate).length, most = limitsOf(d.me).tasks;
  const seeDone = rows.length > open && kit.ui.tables.mine?.view !== "Done" && { title: "See done tasks", small: true, do: "seeDone" };
  const full = most !== null && rows.length >= most && { tone: "warn", icon: "layers", req: "REQ-41", title: `Your plan is full: ${number(rows.length)} of ${number(most)} tasks.`, text: "All of them stay. To add one, delete another, or choose a bigger plan.", short: [`Plan full: ${number(rows.length)} of ${number(most)} tasks.`, "Delete one, or choose a bigger plan."], under: true, acts: [seeDone, { title: "See plans", small: true, look: "main", to: "plan" }] };
  // On a phone the views right below have these numbers already.
  return kit.head({ title: "My tasks", text: rows.length && small() ? "" : rows.length ? `${many(open, "task", "tasks")} to do${late ? `, ${late} overdue` : ""}.` : "Only you see them, and the people you share them with." }) + tells(d, OFF_TASKS, full) + addForm(d)
    + kit.grid(taskTable({ id: "mine", box: "w8", req: "REQ-5 REQ-7 REQ-11", label: "My tasks", rows, few: rows.length < 60 ? "This account has only a few tasks" : undefined, view, search: ["text"], find: small() ? "Search" : "Search your tasks", orders: ORDERS,
      views: [{ title: "All" }, { title: "To do", of: (t) => !t.done }, { title: "Overdue", of: isLate, tone: "bad" }, { title: "Done", of: (t) => t.done }], filters: [{ title: "Due", of: dueGroup, options: DUE }, { title: "Shared", of: (t) => (t.people.length ? "Shared" : "Only me"), options: ["Shared", "Only me"] }],
      empty: { icon: "list", title: "No tasks yet", text: "Type your first one in the box above." } }), `<div class="w4 pile">${comingUp(d)}${planMeter(d)}</div>`);
}
function sharedPage([view], d) {
  if (d.broken) return unread(d, "Shared with me");
  const rows = sharedWith(d), open = rows.filter((t) => !t.done && !t.archived).length;
  return kit.head({ title: "Shared with me", text: rows.length ? `${small() ? "" : `${many(open, "task", "tasks")} to do. `}A tick counts for everyone on the task.` : "Tasks that other people share with you." }) + tells(d, OFF_TASKS)
    + taskTable({ id: "shared", req: "REQ-14 REQ-17", label: "Shared with me", rows, few: rows.length < 60 ? "Only a few people share with this account" : undefined, view, search: ["text", (t) => t.owner?.name || "Deleted account", (t) => t.owner?.email || ""], find: small() ? "Search" : "Search by task, name or email", orders: [{ title: "Newest first", value: sharedAt, down: true }, ...ORDERS.slice(1)],
      views: [{ title: "All" }, { title: "To do", of: (t) => !t.done && !t.archived }, { title: "Overdue", of: isLate, tone: "bad" }, { title: "Done", of: (t) => t.done && !t.archived }, { title: "Archived", of: (t) => !!t.archived }],
      filters: [{ title: "Shared by", of: (t) => t.owner?.name || "Deleted account" }, { title: "You can", of: (t) => (t.archived ? "Nothing, it's archived" : myShare(t).mode), options: [...MODES, "Nothing, it's archived"] }, { title: "Due", of: dueGroup, options: DUE }],
      empty: { icon: "people", title: "No tasks shared with you yet", text: "When somebody shares a task with you, it appears here at once, and you get a notification and an email." } });
}

/* ---------- one task ---------- */
const MODE_SAYS = { "View only": "You can see this task.", Update: "You can see this task, and tick or untick it.", Edit: "You can tick this task, and change its wording, due date and reminder time." };
const whenRow = (icon, title, text, acts) => `<li><span class="k-pic main">${kit.icon(icon)}</span><div><b>${esc(title)}</b><small>${esc(text)}</small></div>${acts ? `<div class="k-acts">${kit.buttons(acts)}</div>` : ""}</li>`;
/* The whole task in one card: tick it, read all of it, and see its dates. The headline has the wording already, so it stands here only if it was cut. */
const stateSays = (t, can) => `${t.done && t.doneAt ? `Ticked ${kit.soft(when(t.doneAt))}. ` : ""}Added ${kit.soft(when(t.made))}.${t.waiting ? " A change waits to be sent." : ""}${!can.tick && !t.archived ? " You can't tick it." : ""}`;
/* What the reminder will do. While a change waits, only what was last saved is sure, so nothing is promised. */
const willRing = (x) => !x.done && !!x.remind && x.remind > new Date();
function remindSays(t, can) {
  if (t.archived) return "Archived tasks send no reminders";
  if (t.waiting && t.online) {
    const before = willRing(t.online), after = willRing(t);
    if (before && !after) return `${t.remind ? "May" : "The old one may"} still be sent if the connection doesn't return in time`;
    if (after && !before) return "Sent only if the connection returns in time";
    if (before && +t.online.remind !== +t.remind) return `Until the connection is back, ${exact(t.online.remind)} still counts`;
  }
  if (!t.remind) return can.edit ? "It can be set with or without a due date" : "Nobody has set one";
  return t.remind < new Date() ? "This reminder is over" : t.done ? "Not sent while the task is ticked" : "Sent once, to everyone on the task";
}
const taskCard = (t, can) => kit.card({ req: "REQ-7 REQ-10 REQ-18", body: `${t.text.length > 60 ? `<p class="wording">${esc(t.text)}</p>` : ""}<ul class="when">${[
  `<li>${tickBox(t, "large")}<div><b>${t.done ? "Done" : t.archived ? "It was not done" : "To do"}</b><small>${stateSays(t, can)}</small></div></li>`,
  whenRow("calendar", t.due ? dueText(t) : "No due date", t.due ? (isLate(t) ? "Overdue" : t.done || t.archived ? "Due date" : `Due ${kit.soft(near(t.due))}`) : "A task needs no date", can.edit && [{ title: t.due ? "Change date" : "Set a date", small: true, open: "edit", arg: t.id }, t.due && { title: "Remove date", small: true, look: "quiet", do: "noDue", arg: t.id }]),
  whenRow("bell", t.remind ? exact(t.remind) : "No reminder", remindSays(t, can), can.edit && [{ title: t.remind ? "Change time" : "Set a reminder", small: true, open: "edit", arg: t.id }, t.remind && t.remind > new Date() && { title: "Remove reminder", small: true, look: "quiet", do: "noRemind", arg: t.id }]),
].join("")}</ul>` });
const gone = (title, to) => kit.head({ title: "This task isn't here", path: [[title, to]] }) + kit.card({ title: "Nothing to show", body: kit.empty({ icon: "search", title: "No such task in your list", text: "It was deleted, or it isn't shared with you.", acts: [{ title: `Go to “${title}”`, look: "main", to }] }) });
const taskBadge = (t) => ` ${t.archived ? badge("Archived") : t.done ? badge("Done", "good") : isLate(t) ? badge("Overdue", "bad") : isToday(t) ? badge("Today", "warn") : badge("To do", "main")}`;
function onePage([id], d) {
  const t = taskOf(id) || (id ? null : taskOf("tpune")), can = t && rights(t);
  if (!t || !can.own) return gone("My tasks", "tasks");
  const most = Math.min(20, limitsOf(d.me).people);
  return kit.head({ path: [["My tasks", "tasks"]], title: cut(t.text, 60), after: taskBadge(t), acts: [{ title: "Delete", icon: "trash", open: "remove", arg: t.id }, onlineOnly({ title: "Share", icon: "addPerson", open: "share", arg: t.id }), { title: "Edit", icon: "edit", look: "main", open: "edit", arg: t.id }] }) + tells({ ...d, notices: [], permit: "" }, OFF_TASKS)
    + kit.grid(`<div class="w7">${taskCard(t, can)}</div>`, kit.card({ size: "w5", title: "People on this task", text: `${t.people.length} of ${most} on your plan ${planName(d.me)}`, req: "REQ-12 REQ-13", acts: [onlineOnly({ title: "Add a person", icon: "plus", small: true, open: "share", arg: t.id })],
      body: t.people.length ? `<ul class="mates">${t.people.map((p) => mate(p.user, d.offline ? button({ title: p.mode, small: true, off: true }) : kit.menu({ id: `mode-${t.id}-${p.user.id}`, title: p.mode, class: "k-btn small", items: () => [...MODES.map((m) => ({ title: m, on: m === p.mode, do: "mode", arg: `${t.id}|${p.user.id}|${m}` })), "-", { title: "Remove from the task", icon: "close", danger: true, do: "unshare", arg: `${t.id}|${p.user.id}` }] }))).join("")}</ul>` : kit.empty({ icon: "people", title: "Only you see it", text: "Share it with somebody who has an account. You choose what they may do." }) }), nextOnes(d, t));
}
function sharedOne([id], d) {
  const t = taskOf(id) || (id ? null : taskOf("tprojector")), mine = t && myShare(t);
  if (!t || !mine) return gone("Shared with me", "shared");
  const can = rights(t), o = t.owner;
  return kit.head({ path: [["Shared with me", "shared"]], title: cut(t.text, 60), after: taskBadge(t), acts: [{ title: "Remove from my list", icon: "leave", open: "leaveTask", arg: t.id }, can.edit && { title: "Edit", icon: "edit", look: "main", open: "edit", arg: t.id }] }) + tells({ ...d, notices: [], permit: "" }, OFF_TASKS)
    + (t.archived ? kit.note({ icon: "archive", req: "REQ-17", title: "Archived.", text: `${o ? "Its owner deleted it" : "Its owner deleted their account"} ${kit.soft(when(t.archived))}. You can still read it, but nobody can change it.` }) : "")
    + kit.grid(`<div class="w7">${taskCard(t, can)}</div>`, kit.card({ size: "w5", title: "Shared by", req: "REQ-13 REQ-16", body: `${o ? `<ul class="mates">${mate(o)}</ul>` : `<p>${badge("Deleted account")}</p>`}${t.archived ? "" : `<div class="you-can"><span class="k-pic main">${kit.icon(ACCESS[mine.mode])}</span><div><b>${mine.mode}</b><p class="k-soft">${MODE_SAYS[mine.mode]} Only the owner can share or delete it.</p></div></div>`}` }), nextOnes(d, t));
}
function editForm(t) {
  const d = D(), day = (v, c) => (v ? new Date(`${v}T${c || "12:00"}`) : null), sameRemind = (v) => t.remind && iso(t.remind) === v.day && clock(t.remind) === v.at;
  return kit.form({ id: "edit", values: { text: t.text, due: iso(t.due), time: t.timed ? clock(t.due) : "", day: iso(t.remind), at: clock(t.remind) }, fields: [
    { name: "text", title: "Wording", type: "long", missing: "A task can't be empty. The old wording stays.", check: wording, hint: (v) => `${v.text.trim().length} of 200 characters` },
    [{ name: "due", title: "Due date", type: "date", free: true }, { name: "time", title: "Due time", type: "time", free: true, check: (v, all) => (all.due ? "" : "Choose a date too. A time alone can't be saved.") }],
    [{ name: "day", title: "Reminder day", type: "date", free: true, check: (v, all) => (!all.at ? "Choose a time too." : !sameRemind(all) && day(v, all.at) <= new Date() ? "This time has passed. Choose a later one." : "") }, { name: "at", title: "Reminder time", type: "time", free: true, check: (v, all) => (all.day ? "" : "Choose a day too.") }]],
  after: () => '<p class="k-quiet">One reminder, sent once, to the owner and everyone on the task.</p>',
  save: (v) => {
    if (!rights(t).edit) { kit.toast("Not saved. The owner changed your access to this task.", { icon: "warning" }); return true; }
    if (fails()) return false;
    const undo = keep(t, ["text", "due", "timed", "remind"]);
    Object.assign(t, { text: v.text.trim(), due: day(v.due, v.time), timed: !!v.time, remind: day(v.day, v.at), ...waits(t) });
    log(d.me, "Task changed", "Tasks");
    return changed(d.offline ? "Changed" : t.people.length ? "Saved for everyone on the task" : "Saved", undo);
  } });
}

/* ---------- notifications ---------- */
function newsOf(u) {
  if (u.news) return u.news;
  const d = D(), list = [], now = new Date();
  for (const t of d.tasks) {
    const on = t.people.some((p) => p.user === u), what = `“${t.text}”${t.due ? `, due ${dueText(t)}` : ""}`, who = t.owner?.name || "Deleted account", from = t.owner ? `\n${mailSoft(t.owner.email)}` : ""; // The address has a line of its own.
    if (on) list.push({ id: `s${t.id}`, title: `${who} shared a task with you`, text: what + from, about: "Shared tasks", icon: "people", at: new Date(+t.made + 5 * MIN), to: `shared-task/${t.id}` });
    if (on && t.archived) list.push({ id: `a${t.id}`, title: `${who} deleted a shared task`, text: `${what}. You can still read it.${from}`, about: "Shared tasks", icon: "archive", at: t.archived, to: `shared-task/${t.id}` });
    if ((on || t.owner === u) && !t.archived && t.remind && t.remind < now && (!t.done || t.doneAt > t.remind)) list.push({ id: `r${t.id}`, title: "Reminder", text: what + from, about: "Reminders", icon: "bell", tone: "warn", at: t.remind, to: `${t.owner === u ? "task" : "shared-task"}/${t.id}` });
  }
  for (const n of d.notices) if (n.at > u.since) list.push({ id: `w${n.id}`, title: "Notice from the app", text: n.text, about: "Notices", icon: "horn", at: n.at, open: "readNotice", arg: n.id });
  u.news = list.sort((a, b) => b.at - a.at).map((n, i) => ({ ...n, seen: i > 3 }));
  return u.news;
}
const newsPage = (_, d) => kit.head({ title: "Notifications", text: "Shared tasks, reminders and notices.", acts: [{ title: "Mark all as read", icon: "check", do: "seenAll" }] }) + tells({ ...d, notices: [] }, "New notifications come when the connection is back.") + newsList("news", newsOf(d.me), "Shared tasks, reminders and notices will be here.");

/* ---------- plan and payments ---------- */
const mainState = (u) => (D().unsure ? badge("Not known yet", "warn") : !u.sub ? "" : badge({ renews: "Renews monthly", ends: "Cancelled", gift: "Given to you free", days: "Free days" }[u.sub.state], u.sub.state === "renews" ? "good" : "warn"));
function planPage(_, d) {
  const me = d.me, s = me.sub, most = limitsOf(me), own = d.payments.filter((p) => p.user === me).sort((a, b) => b.at - a.at), have = mineOf(d).length, crowd = Math.max(0, ...mineOf(d).map((t) => t.people.length)), moves = s && ["renews", "ends"].includes(s.state);
  const waiting = d.paying && new Date(+d.paying.at + 15 * MIN);
  const offer = (p) => { const now = s ? s.plan === p.id : p.id === "free"; if (now && !(s?.state === "ends" && p.id !== "free")) return { title: "Your plan now", off: true }; if (p.id === "free") return s?.state === "renews" ? { title: "Go to Free", open: "cancelPlan" } : { title: "Free comes next", off: true }; if (s?.to?.plan === p.id) return { title: `Starts on ${date(s.next)}`, off: true }; return { title: now ? `Renew ${p.name}` : moves ? `Move to ${p.name}` : `Buy ${p.name}`, look: p.star ? "main" : "", open: "buy", arg: p.id }; };
  // A button is ready to use only while it would work: not without internet, and not while a payment waits.
  const act = (p) => { const b = offer(p); return b.off || !(d.offline || d.paying) ? b : !d.offline && d.paying.plan === p.id ? { title: "Payment is waiting", off: true } : { ...b, look: "", off: true }; };
  const needs = NEEDS, perText = (n) => (n ? `Up to ${n}` : "0"), withNeeds = (html) => (d.offline ? html.replace(/(<button[^>]*>)([^<]*)(<\/button>)(?=<\/section>)/g, (m, _a, title) => m + (/^(Go to|Move to|Renew|Buy) /.test(title) ? needs : small() ? "" : '<small class="needs" aria-hidden="true">&nbsp;</small>')) : html);
  return kit.head({ title: "Plan and payments", text: "What you have now, what else there is, and what you paid." })
    + (d.unsure ? tell({ tone: "warn", req: "REQ-29", title: `It isn't known yet whether ${planName(me)} is cancelled.`, text: "The connection was lost before the answer came. This page shows the true state as soon as the internet is back." })
      : d.offline ? tell({ tone: "warn", req: "REQ-29", title: "You're offline.", text: `Paying, cancelling and moving to another plan need internet.${s?.state === "renews" ? ` ${planName(me)} is not cancelled and still renews.` : " Nothing is bought or changed."}` }) : "")
    + (d.planNote ? tell({ tone: d.planNote.tone, title: d.planNote.title, text: d.planNote.text, acts: [{ title: "Got it", small: true, do: "planRead" }] }) : "")
    + (d.paying ? tell({ tone: "warn", req: "REQ-42", title: `A payment of ${money(d.paying.price)} for ${planOf(d.paying.plan).name} is waiting.`, text: `If it isn't confirmed by ${time(waiting)}, it is cancelled, and you can try again.`, acts: [{ title: "Go on paying", small: true, look: "main", open: "pay", off: d.offline }] }) : "")
    + (s?.to ? tell({ icon: "calendar", req: "REQ-42", title: `${planOf(s.to.plan).name} starts on ${date(s.next)}.`, text: `${money(s.to.first)} is charged on that day. Until then you keep ${planName(me)}, and nothing is charged.`, acts: [{ title: `Stay on ${planName(me)}`, small: true, do: "stay", off: d.offline }] }) : "")
    + kit.grid(kit.card({ size: "w7", title: `You are on ${planName(me)}`, req: "REQ-43", acts: s?.state === "renews" ? [d.offline && !small() && needs, { title: "Cancel the plan", small: true, open: "cancelPlan", off: d.offline }] : [], body: `${kit.facts([s && ["State", mainState(me)], ["Price", s?.price ? `${money(s.price)} a month` : money(0)],[s ? (s.state === "renews" && !s.to ? "Next payment" : "Runs until") : "Next payment", d.unsure ? "Not known yet" : s ? date(s.next) : "None"], ["People on one task", `Up to ${most.people}`], ...textWays().map((w) => [`${w} reminders a day`, perText(perDay(most, w))])])}${d.offline && small() && s?.state === "renews" ? '<p class="k-quiet gap">Cancelling needs internet.</p>' : ""}` }),
      kit.card({ size: "w5", title: "What you use", req: "REQ-41", body: `<div class="pile">${kit.meter({ title: "Tasks of your own", value: have, of: most.tasks || 0, show: most.tasks === null ? `${number(have)}, no limit` : undefined })}${kit.meter({ title: "Most people on one of your tasks", value: crowd, of: most.people })}${textWays().map((w) => kit.meter({ title: `${w} reminders today`, value: me.sent[w], of: daily(me, w), show: perDay(most, w) ? undefined : `Not in ${planName(me)}` })).join("")}</div>${most.tasks !== null && have >= most.tasks ? '<p class="k-soft gap">All your tasks stay, but you can\'t add more until you are under the limit.</p>' : ""}${crowd > most.people ? `<p class="k-soft gap">Everyone stays on your tasks, but you can't add a person to a task that has ${number(most.people)} or more.</p>` : ""}` }))
    + `<div class="line"><h2>Plans</h2><p>Have a coupon? You enter it before you pay.</p></div>${withNeeds(offersOf(d.plans.filter((p) => p.on).map((p) => ({ title: p.name, star: p.star, price: money(p.price), per: p.price ? "including GST, a month" : "for as long as you like", gets: gets(p), req: "REQ-40", act: act(p) }))))}`
    + '<div class="line"><h2>Your payments</h2><p>Open one to see its GST invoice.</p></div>' + listOf({ id: "my-payments", req: "REQ-45", label: "Your payments", rows: own, few: "One person pays once a month", search: ["plan", "invoice", "coupon"], find: "Search by plan or invoice", filters: [{ title: "State", of: (p) => p.state }], sort: { by: "Day", down: true }, name: (p) => p.invoice || "failed payment", open: "invoice",
      columns: [{ title: "Plan", value: (p) => p.plan, show: (p) => `${esc(p.plan)}, ${p.kind.toLowerCase()}<small>${p.invoice || "No invoice"}</small>` }, { title: "Day", value: (p) => +p.at, show: (p) => date(p.at) }, { title: "Coupon", value: (p) => p.coupon, show: (p) => esc(p.coupon || "–") }, { title: "Amount", right: true, value: (p) => p.amount, show: (p) => money(p.amount) }, { title: "State", value: (p) => p.state, show: payState }],
      acts: (p) => [{ title: p.invoice ? "GST invoice" : "Details", icon: "list", open: "invoice", arg: p.id }], empty: { icon: "card", title: "No payments yet", text: "When you buy a plan, each payment and its GST invoice are here." } }, payCard(true));
}
function buyPanel(id) {
  const d = D(), me = d.me, p = planOf(id), s = me.sub, later = s && ["renews", "ends"].includes(s.state), q = quote(p, me, kit.values("buy").coupon);
  if (d.paying) return { title: "A payment is already waiting", body: kit.says([`${money(d.paying.price)} for ${planOf(d.paying.plan).name} isn't confirmed yet.`, `You can try again after ${time(new Date(+d.paying.at + 15 * MIN))}.`]), acts: [{ title: "Close", kit: "hide" }, { title: "Go on paying", look: "main", open: "pay" }] };
  const same = later && s.plan === id, start = later ? date(s.next) : "", save = later ? `${same ? "Renew" : "Move"} on ${start}` : q.days ? `Start ${q.days} free days` : q.price ? `Pay ${money(q.price)}` : "Start for ₹0";
  return { panel: true, title: `${later ? (same ? "Renew" : "Move to") : "Buy"} ${p.name}`, text: later ? `You keep ${planName(me)} until ${start}. Nothing is charged today.` : "The plan starts as soon as the payment is confirmed.", form: "buy", save, req: "REQ-42 REQ-48", body: kit.form({ id: "buy", fields: [{ name: "coupon", title: "Coupon code", free: true, check: (v) => couponProblem(v, p, me), like: "Such as SAVE50" }],
    after: (v) => { const now = quote(p, me, v.coupon); return `${now.c ? kit.note({ icon: "ticket", title: `${now.c.code}:`, text: couponGives(now.c) }) : ""}${kit.facts([[`${p.name}, one month`, money(p.price)], now.c && !now.days && ["Coupon", `− ${money(p.price - now.price)}`], [later ? `To pay on ${start}` : "To pay now", `<b class="sum">${money(now.price)}</b>${now.price ? " including GST" : ""}`], now.price ? ["GST invoice", "By email"] : null])}${kit.says(now.days ? [`₹0 for ${now.days} days, then Free, no renewal.`, "No payment details are needed."] : !now.price ? ["₹0 for one month, then Free, no renewal.", "No payment details are needed."] : later ? [`${p.name} starts on ${start}. ${money(now.price)} is charged on that day, and not before.`, same ? "The price and limits of today count for the new months." : `The renewal of ${planName(me)} is cancelled at the payment service.`, `After that it renews for ${money(p.price)} a month until you cancel.`, "The payment service may ask you to approve the new amount. Nothing is taken then."] : [`It renews every month for ${money(p.price)} until you cancel.`])}`; },
    save: (v) => {
      const now = quote(p, me, v.coupon), use = (got) => { const one = now.c && { user: me, email: me.email, at: new Date(), got }; if (one) now.c.usedBy.push(one); return one; };
      if (later) { freeCoupon(me); s.to = { plan: p.id, price: p.price, first: now.price, coupon: now.c, used: use(`₹${p.price - now.price} off`) }; log(me, `Move to ${p.name} planned`, "Plan and payments"); kit.toast(`${p.name} starts on ${start}. Nothing is charged until then`); return true; }
      if (now.price) { d.paying = { plan: p.id, price: now.price, coupon: now.c?.code || "", at: new Date() }; kit.show("pay"); return true; }
      startPlan(me, p, { state: "days", days: now.days || Math.round((monthsOn(safeDay(new Date()), 1) - Date.now()) / DAY) }); use(now.days ? `${now.days} free days` : "One month at ₹0"); log(me, "Coupon used", "Plan and payments");
      kit.toast(`You are on ${p.name} until ${date(me.sub.next)}. Nothing was charged`);
      return true;
    } }) };
}

/* ---------- reminder settings ---------- */
const WAY_SAYS = { Notification: ["bell", "On each device where you allow it, with its usual sound"], Email: ["mail", "To the email of your account"], SMS: ["phone", "To your mobile number"], WhatsApp: ["message", "To your mobile number"] };
function remindersPage(_, d) {
  const me = d.me, text = textWays(), top = { SMS: limitsOf(me).sms, WhatsApp: limitsOf(me).wa }, plan = planName(me), none = (w) => text.includes(w) && !top[w], lacks = text.some(none);
  const form = `daily-${text.map((w) => `${daily(me, w)}of${top[w]}`).join("-")}`; // A form of its own for each state, so that it never shows the numbers of another plan.
  const device = { ask: ["Not allowed yet on this device", onlineOnlyHtml({ title: "Allow notifications", look: "main", small: true, open: "permit" })], yes: ["Allowed on this device", badge("Allowed", "good")], no: ["Blocked on this device", badge("Blocked", "bad")] }[d.permit];
  // What this card promises is true only while notifications are on, and while there is internet.
  const here = !me.ways.Notification ? whenRow("bell", "Notifications are off, so nothing rings here", "To be reminded on this device, switch on “Notification” above.")
    : whenRow("screen", device[0], d.permit === "no" ? "Open the settings of this site in your browser, choose “Notifications”, and then “Allow”." : d.offline ? "Without internet, no notifications come to this device." : "Notifications also come while the app is closed, where the device can do that.", [device[1]])
      + (d.offline ? whenRow("horn", "Nothing rings without internet", "Reminders that are due after the connection is back ring here again.") : whenRow("horn", "It rings while the app is open", "A due reminder rings until you stop it, as far as this browser and device allow sound."));
  return kit.head({ title: "Reminder settings", text: "They count for you only. Others on a task choose their own." }) + (d.offline ? kit.note({ tone: "warn", title: "No internet.", text: "You can look at your settings. Changes are refused until the connection is back." }) : "")
    + kit.grid(`<div class="w7 pile">${kit.card({ title: "How we remind you", req: "REQ-22 REQ-49", body: kit.rows(WAYS.filter(offered).map((w) => ({ icon: WAY_SAYS[w][0], title: w, text: none(w) ? `0 a day. ${plan} doesn't include ${w}.` : text.includes(w) && !me.phone ? "Needs a confirmed mobile number" : WAY_SAYS[w][1], control: kit.toggle({ on: wayOn(me, w), label: w, do: "way", arg: w, off: none(w) }) }))) + (lacks ? `<div class="k-acts gap">${button({ title: "See plans", small: true, to: "plan" })}</div>` : "") })}
      ${offered("Notification") ? kit.card({ title: "This device", req: "REQ-21", body: `<ul class="when">${here}</ul>` }) : ""}</div>`,
    `<div class="w5 pile">${text.length ? kit.card({ title: "Mobile number", text: `Needed for ${listed(text)}. Indian numbers only.`, req: "REQ-23", body: me.phone ? `<p class="phone">${esc(me.phone)} ${badge("Confirmed", "good")}</p><div class="k-acts gap">${button({ title: "Change number", small: true, open: "phone" })}${button({ title: "Remove number", small: true, look: "quiet", open: "dropPhone" })}</div>` : `<p class="k-soft">You haven't added one. We send a code to check that it's yours.</p><div class="k-acts gap">${button({ title: "Add a number", icon: "plus", open: "phone" })}</div>` })
      + kit.card({ title: "Most messages in a day", text: `Your plan ${plan}: ${lacks ? "" : "up to "}${textLimits(limitsOf(me))}.`, req: "REQ-24", body: kit.form({ id: form, values: Object.fromEntries(text.map((w) => [w, String(daily(me, w))])), fields: [text.map((w) => ({ name: w, title: `${w} a day`, check: (v) => (!/^\d+$/.test(v.trim()) ? "Use a whole number, such as 3." : Number(v) > top[w] ? (top[w] ? `The highest on ${plan} is ${top[w]}.` : `${plan} doesn't include ${w}. The highest is 0.`) : "") }))],
        after: () => '<p class="k-quiet">Counted from midnight to midnight, India time. What is over your number isn\'t sent, but your other ways still work.</p>' + button({ title: "Save numbers", look: "main", form }), save: (v) => { if (stopped("Your number")) return false; for (const w of text) if (Number(v[w]) !== daily(me, w)) me.daily[w] = Number(v[w]); log(me, "Reminder settings changed", "Settings"); kit.toast("Your numbers are saved"); return true; } }) }) : kit.card({ title: "Good to know", body: '<p class="k-soft">A reminder goes out once, at the time that is set on the task. A ticked task sends none.</p>' })}</div>`);
}

/* ---------- profile ---------- */
const held = (rows) => `<dl class="held">${rows.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${v}</dd></div>`).join("")}</dl>`;
const nameField = { name: "name", title: "Name", missing: "Type a name of 1 to 60 characters.", check: (v) => (v.trim().length > 60 ? `This has ${v.trim().length} characters. A name can have 60.` : "") };
/* The seven rights of both laws, each with the way to use it. */
const rightsOf = (d) => [
  ["See your data", "This page shows it."], ["Correct it", `${link("profile/about", "Change name, photo or email")}`], ["Erase it", `${link("profile/delete", "Delete your account")}`], ["Take it along", "“Download my data” gives one file that other services can read."],
  ["Object to a use", "Write to the privacy contact."], ["Limit a use", "Write to the privacy contact."], ["Take back consent", "Remove your photo or number, or switch a reminder way off. Everything else keeps working."],
];
const contactLines = (d) => `<p>${esc(d.contact.name)}</p><p class="mail"><a class="k-link" href="mailto:${esc(d.contact.email)}">${mailHtml(d.contact.email)}</a></p>`;
/* What the file of "Download my data" holds: the first few of each part, and how many more there are. */
function fileBody(d) {
  const me = d.me, own = mineOf(d), shared = sharedWith(d), pays = d.payments.filter((p) => p.user === me);
  const part = (title, list, show) => `<section><h3>${esc(title)}${list.length ? ` <i>${number(list.length)}</i>` : ""}</h3>${list.length ? `<ul>${list.slice(0, 3).map((x) => `<li>${show(x)}</li>`).join("")}${list.length > 3 ? `<li class="rest">and ${number(list.length - 3)} more</li>` : ""}</ul>` : '<p class="k-quiet">There are none.</p>'}</section>`;
  // The address has a line of its own, and what the person may do stands below it.
  const sharer = (u, mode) => `<div class="file-who"><span class="mail">${u ? mailHtml(u.email) : "Deleted account"}</span><small>${esc(mode)}</small></div>`;
  const ways = [["Notification", "Email", "SMS", "WhatsApp"].filter((w) => wayOn(me, w)), textWays().map((w) => `${daily(me, w)} ${w} a day`)];
  return `<div class="file">
    <section><h3>Profile</h3><div class="file-me">${kit.face(me.name, "", me.photo)}<div><b>${esc(me.name)}</b><span class="mail">${mailHtml(me.email)}</span><span>${esc(me.phone || "No phone number")}</span></div></div></section>
    ${part("Your tasks", own, (t) => `<b>${esc(t.text)}</b><span>${[t.done ? "Done" : "To do", t.due && `due ${dueText(t)}`, t.remind && `reminder ${exact(t.remind)}`].filter(Boolean).join(", ")}</span>${t.people.map((p) => sharer(p.user, p.mode)).join("")}`)}
    ${part("Tasks shared with you", shared, (t) => sharer(t.owner, t.archived ? "Archived" : myShare(t).mode))}
    <section><h3>Settings</h3><ul><li><span>Reminders: ${esc(ways[0].length ? listed(ways[0]) : "all switched off")}</span></li>${ways[1].length ? `<li><span>At most ${esc(listed(ways[1]))}</span></li>` : ""}</ul></section>
    <section><h3>Plan</h3><ul><li><b>${esc(planName(me))}</b><span>${esc(subText(me))}</span></li></ul></section>
    ${part("Payments", pays, (p) => `<b>${esc(p.plan)}, ${money(p.amount)}</b><span>${date(p.at)}, ${p.state.toLowerCase()}${p.invoice ? `, ${esc(p.invoice)}` : ""}</span>`)}
    ${part("History", me.history, (e) => `<b>${esc(e.what)}</b><span>${exact(e.at)}</span>`)}</div>`;
}
const PROFILE = {
  about: (d) => kit.card({ title: "About you", req: "REQ-27", body: `${kit.photo({ name: d.me.name, photo: d.me.photo, do: "myPhoto", text: "JPG, PNG or WebP, up to 5 MB. You don't need one." })}<hr class="rule"><div class="narrow">${kit.form({ id: "me", values: { name: d.me.name }, fields: [nameField], after: () => `<p class="k-quiet">People you share tasks with see your photo and name, and so does the person who runs the app. Both are erased with your account.</p>${button({ title: "Save name", look: "main", form: "me" })}`, save: (v) => { if (stopped("Your name")) return false; d.me.name = v.name.trim(); kit.toast("Your name is saved"); return true; } })}</div>` })
    + kit.card({ title: "Email and password", req: "REQ-27", body: `${held([["Email", `<span class="mail whole">${mailHtml(d.me.email)}</span>`]])}${d.newMail ? kit.note({ icon: "mail", title: "Open the link in your new mailbox.", text: "It works for 24 hours. Until then, this email stays." }) : ""}<div class="k-acts gap">${button({ title: "Change email", small: true, open: "newMail" })}${button({ title: "Get a link for a new password", small: true, open: "passLink" })}</div>` })
    + kit.card({ title: "Devices that are signed in", body: kit.rows([{ icon: "screen", title: "This device", text: `Signed in until ${date(kit.day(30))}` }, { icon: "phone", title: "Phone, Chrome", text: `Signed in until ${date(kit.day(17))}` }]) }),
  data: (d) => {
    const me = d.me, map = new Map(); mineOf(d).forEach((t) => t.people.forEach((p) => map.set(p.user, (map.get(p.user) || 0) + 1)));
    const pays = d.payments.filter((p) => p.user === me), on = WAYS.filter((w) => wayOn(me, w));
    return kit.card({ title: "A copy of your data", req: "REQ-53", body: `<div class="copy"><span class="k-pic main">${kit.icon("arrowDown", 22)}</span><p>One file with your profile, tasks, sharing, settings, plan, payments and history. We ask for your password first.</p>${onlineOnlyHtml({ title: "Download my data", look: "main", open: "myFile" })}</div>` })
      + kit.card({ title: "What we hold about you", req: "REQ-27 REQ-54", body: held([["Name and photo", `<span class="held-me">${kit.face(me.name, "s", me.photo)}${esc(me.name)}</span>`], ["Email", `<span class="mail whole">${mailHtml(me.email)}</span>`], ["Mobile number", me.phone ? `<span class="held-line">${esc(me.phone)} <button type="button" class="k-link" data-open="dropPhone">Remove number</button></span>` : "None"], ["Reminders", esc(on.length ? listed(on) : "All switched off")], ...(textWays().length ? [["Most in a day", esc(listed(textWays().map((w) => `${daily(me, w)} ${w}`)))]] : []), ["Tasks of your own", number(mineOf(d).length)], ["Plan", `${esc(planName(me))}. ${esc(subText(me))}`], ["Payments", `${many(pays.length, "payment", "payments")}. ${link("plan", "See them all")}`]]) })
      + kit.card({ title: "People you share tasks with", text: map.size ? `${many(map.size, "person", "people")}` : "Nobody at the moment", body: map.size ? `<ul class="mates">${[...map].map(([u, n]) => mate(u, `<span class="k-quiet">${many(n, "task", "tasks")}</span>`)).join("")}</ul>` : '<p class="k-soft">When you share a task, the person shows here.</p>' })
      + kit.card({ title: "Your rights", req: "REQ-55", text: "Under India's DPDP law and Europe's GDPR", body: `${held(rightsOf(d))}<div class="ask"><div><b>Privacy contact</b>${contactLines(d)}<p class="k-quiet">You get an answer within 1 month.</p></div><div><b>Not content with the answer?</b><p class="k-soft">Complain to the Data Protection Board of India, or in Europe to the data protection authority of your country.</p><p>${link("privacy", "Read the privacy notice")}</p></div></div>` });
  },
  delete: (d) => { const n = mineOf(d).filter((t) => t.people.length).length; return kit.card({ title: "Delete your account", req: "REQ-28", body: `${kit.says(["All your data is erased at once: your profile, tasks, settings and history, and messages to you that failed.", n ? `${many(n, "task", "tasks")} that you share stay visible to the others as “Archived”, without your name, photo and email.` : "You share no tasks, so nothing stays with others.", "You leave the tasks that others share with you. They keep them.", "A monthly renewal stops. The running month isn't paid back.", "Records of your payments and invoices stay. If you asked for phone codes today, their number is counted until midnight, not linked to you."])}${button({ title: "Delete my account", look: "danger", open: "deleteMe" })}` }); },
};
function profilePage([part], d) {
  const now = PROFILE[part] ? part : "about";
  return kit.head({ title: "Your profile", text: `With us since ${date(d.me.since)}.` }) + (d.offline ? kit.note({ tone: "warn", title: "No internet.", text: "You can look at everything here. Changes are refused until the connection is back." }) : "")
    + kit.sections({ now, items: [{ id: "about", icon: "person", title: "Profile", to: "profile/about" }, { id: "data", icon: "shield", title: "Your data", to: "profile/data" }, { id: "delete", icon: "trash", title: "Delete account", to: "profile/delete" }], body: PROFILE[now](d) });
}

/* ---------- privacy notice ---------- */
function noticeText(d, hi) {
  const services = hi ? listed(["होस्टिंग", "ईमेल", ...textWays(), "भुगतान"], "और") : listed(["hosting", "email", ...textWays(), "payments"]);
  return hi ? [
    ["यह सूचना", "यह सूचना भारत के DPDP कानून (डिजिटल व्यक्तिगत डेटा संरक्षण अधिनियम) और यूरोप के GDPR का पालन करती है।"],
    ["हम क्या रखते हैं", "आपका नाम, फ़ोटो (यदि आप जोड़ें), ईमेल, पासवर्ड (पढ़े जा सकने वाले रूप में कभी नहीं), मोबाइल नंबर (यदि आप जोड़ें), कार्य का पाठ, तारीखें और आप किसके साथ साझा करते हैं। साथ ही आपका प्लान, भुगतान और आपके कामों का इतिहास।"],
    ["क्यों, किस कानूनी आधार पर, और कितने समय तक", [
      ["आपका खाता, प्लान और सेटिंग", "आपके साथ हमारा अनुबंध", "जब तक आपका खाता है"],
      ["कार्य, तारीखें, रिमाइंडर और साझा करना", "आपके साथ हमारा अनुबंध", "जब तक आप उन्हें न हटाएँ"],
      ["भुगतान और GST इनवॉइस", "कर कानून", "खाता हटने के बाद भी"],
      ["आपके कामों का इतिहास, और हमारा कार्यों का पाठ देख पाना", "सेवा को सुरक्षित रखने में हमारा हित", "जब तक आपका खाता है"],
      ["जो संदेश नहीं भेजे जा सके, उनकी सूची", "आपके साथ हमारा अनुबंध", "30 दिन, या आपका खाता हटने तक"],
      ["किसी नंबर पर भेजे गए कोड की गिनती", "सेवा को सुरक्षित रखने में हमारा हित", "भारतीय समय से आधी रात तक, किसी खाते से जोड़े बिना"],
      ["फ़ोटो, मोबाइल नंबर और सूचनाएँ", "आपकी सहमति", "जब तक आप सहमति वापस न लें"]]],
    ["सहमति वापस लेना", "अपना फ़ोटो या नंबर हटाएँ, या रिमाइंडर का तरीका बंद करें। बाकी सब पहले की तरह चलता रहेगा।"],
    ["आपका नाम और फ़ोटो कौन देखता है", "जिनके साथ आप कार्य साझा करते हैं और जो आपके साथ साझा करते हैं। वे आपका ईमेल भी देखते हैं।"],
    ["और कौन पढ़ सकता है", "इस ऐप को चलाने वाला व्यक्ति आपके कार्यों का पाठ और आपके कामों का इतिहास पढ़ सकता है।"],
    ["कौन सी सेवाएँ डेटा पाती हैं, और कहाँ", `${services} की सेवाएँ। वे भारत और अमेरिका में काम करती हैं। हर सेवा के साथ लिखित डेटा समझौता है, जो यूरोप से बाहर भेजे गए डेटा की भी रक्षा करता है।`],
    ["विज्ञापन नहीं", "हम विज्ञापन या ट्रैकिंग के लिए कुछ भी न रखते हैं, न इकट्ठा करते हैं।"],
    ["साझा कार्य", "यदि आप साझा कार्य या अपना खाता हटाते हैं, तो बाकी लोग उस कार्य को “Archived” रूप में देखते रहेंगे।"],
    ["आपके अधिकार", "आप अपना डेटा देख सकते हैं, उसकी प्रति ले सकते हैं, उसे सुधार या मिटा सकते हैं, उसके उपयोग को सीमित कर सकते हैं या उस पर आपत्ति कर सकते हैं, और सहमति कभी भी वापस ले सकते हैं। हम एक महीने के भीतर उत्तर देते हैं।"],
    ["शिकायत", "आप नीचे दिए संपर्क को लिख सकते हैं, भारतीय डेटा संरक्षण बोर्ड से शिकायत कर सकते हैं, और यूरोप में अपने देश के डेटा संरक्षण प्राधिकरण से।"],
  ] : [
    ["This notice", "It follows India's DPDP law (Digital Personal Data Protection Act) and Europe's GDPR (General Data Protection Regulation)."],
    ["What we keep", "Your name, a photo if you add one, email, password (never in a readable form), mobile number if you add one, task text, dates, and whom you share with. Also your plan, your payments and a history of your actions."],
    ["Why, for what legal reason, and how long", [
      ["Your account, plan and settings", "Our agreement with you", "As long as you have an account"],
      ["Tasks, dates, reminders and sharing", "Our agreement with you", "Until you delete them"],
      ["Payments and GST invoices", "Tax law", "Also after your account is deleted"],
      ["History of your actions, and our view of task wording", "Our interest in a safe service", "As long as you have an account"],
      ["List of messages that failed", "Our agreement with you", "30 days, or until your account is deleted"],
      ["Count of codes sent to a phone number", "Our interest in a safe service", "Until midnight, India time, not linked to an account"],
      ["Photo, mobile number and notifications", "Your consent", "Until you take it back"]]],
    ["Taking back consent", "Remove your photo or number, or switch a reminder way off. Everything else keeps working."],
    ["Who sees your name and photo", "People you share tasks with, and people who share tasks with you. They see your email too."],
    ["Who else can read it", "The person who runs this app can read the wording of your tasks and the history of your actions."],
    ["Which services receive data, and where", `Services for ${services}. They work in India and the United States. We have a written data agreement with each, which also protects data that leaves Europe.`],
    ["No advertising", "Nothing is stored or collected for advertising or tracking."],
    ["Shared tasks", "If you delete a shared task or your account, the others still see the task as “Archived”."],
    ["Your rights", "You can see your data, get a copy to take with you, have it corrected or erased, limit its use or object to it, and withdraw your consent at any time. We answer within one month."],
    ["Complaints", "Write to the contact below. You can also complain to the Data Protection Board of India, and in Europe to the data protection authority of your country."],
  ];
}
const uses = (rows, hi) => `<div class="uses">${[hi ? ["किसलिए", "कानूनी आधार", "कितने समय तक"] : ["What for", "Legal reason", "How long"], ...rows].map((r) => `<div>${r.map((x) => `<span>${esc(x)}</span>`).join("")}</div>`).join("")}</div>`;
const noticeBody = (d) => { const hi = kit.picked("lang", "en") === "hi"; if (hi && !hasHindi()) return kit.empty({ icon: "globe", title: "This device has no Hindi letters", text: "The notice is there in Hindi too. Please open it on a phone or computer that has Hindi letters, or read it in English." }); return `<article class="legal" lang="${hi ? "hi" : "en"}">${noticeText(d, hi).map(([h, p]) => `<h2>${esc(h)}</h2>${Array.isArray(p) ? uses(p, hi) : `<p>${esc(p)}</p>`}`).join("")}<h2>${hi ? "यूरोप में हमारे प्रतिनिधि" : "Our representative in Europe"}</h2><p>${esc(d.rep.name)}</p><p class="mail"><a class="k-link" href="mailto:${esc(d.rep.email)}">${mailHtml(d.rep.email)}</a></p><h2>${hi ? "गोपनीयता संपर्क" : "Privacy contact"}</h2>${d.contact.name ? `<p>${esc(d.contact.name)}</p><p class="mail"><a class="k-link" href="mailto:${esc(d.contact.email)}">${mailHtml(d.contact.email)}</a></p>` : `<p>${hi ? "अभी नहीं भरा गया है।" : "Not filled in yet."}</p>`}</article>`; };
const langPick = () => kit.pick({ id: "lang", label: "Language", options: [["en", "English"], ["hi", hasHindi() ? "हिन्दी" : "Hindi"]] });
const privacyPage = (_, d) => kit.head({ title: "Privacy notice", text: "What the app keeps about you, and what you can ask for.", acts: [langPick()] }) + kit.grid(kit.card({ size: "w8", body: noticeBody(d) }), `<div class="w4 pile">${kit.card({ title: "Ask about your data", text: "We answer within one month", body: `<p>${esc(d.contact.name)}</p><p class="mail"><a class="k-link" href="mailto:${esc(d.contact.email)}">${mailHtml(d.contact.email)}</a></p>` })}${kit.card({ title: "Do it yourself", body: kit.facts([["What we hold about you", link("profile/data", "See it")], ["A copy of your data", link("profile/data", "Download it")], ["Your name and photo", link("profile/about", "Change them")], ["How we remind you", link("reminders", "Choose")], ["Your account", link("profile/delete", "Delete it")]]) })}</div>`);
const privacyDoor = (_, d) => `<div class="paper"><div><div class="paper-top"><span class="paper-logo"><span class="k-mark">${kit.icon("check", 20)}</span>To-do list</span>${link("sign-up", "Back to create an account")}</div><div class="line"><h1>Privacy notice</h1>${langPick()}</div>${noticeBody(d)}<div class="k-acts gap">${button({ title: "Back to create an account", to: "sign-up" })}${button({ title: "Sign in", look: "quiet", to: "sign-in" })}</div></div></div>`;

/* ---------- before somebody is signed in ---------- */
const signInDoor = (_, d) => gate({ title: "Welcome back", text: "Sign in to see your tasks.", body: `${d.doorNote ? kit.note(d.doorNote) : ""}${signForm("person", [["Forgot password?", "forgot"], ["Create an account", "sign-up"]])}` });
const signUpDoor = (_, d) => (d.contact.name && d.contact.email ? gate({ title: "Create an account", text: "It's free, and you can stay on Free.", body: kit.form({ id: "up", fields: [{ ...nameField, hint: "People you share tasks with see it." }, { name: "mail", title: "Email", type: "email", check: (v) => (d.offline ? "No internet. No account was made." : isMail(v) ? "" : "This isn't a whole email address.") }, { ...newPass, title: "Password" }, { name: "age", title: "I am 18 or older", type: "check", missing: "Only people of 18 or older can have an account." }, { name: "agree", title: `I have read the ${link("privacy-notice", "privacy notice")} and agree to it`, type: "check", missing: "Please agree to the privacy notice. No account was made." }],
  after: () => button({ title: "Create account", look: "main", wide: true, form: "up" }) + button({ title: "I have an account", look: "quiet", wide: true, to: "sign-in" }),
  save: (v) => { d.sentTo = v.mail.trim(); if (!d.users.some((u) => sameMail(u.email, v.mail)) && !sameMail(v.mail, d.owner.email)) d.pending = { name: v.name.trim(), email: v.mail.trim(), pass: v.pass }; kit.go("check-email"); } }) }) : gate({ title: "Sign-up isn't open yet", text: "We're still getting ready. Please come back soon.", body: button({ title: "Back to sign in", wide: true, to: "sign-in" }) }));
const checkDoor = (_, d) => gate({ title: "Check your email", text: "We sent you a link. Open it to confirm your email.", body: `<p class="mail whole strong">${mailHtml(d.sentTo)}</p>${kit.says(["The link works once, for 24 hours.", "Nothing there? Look in the spam folder too."])}${button({ title: "Send a new link", wide: true, do: "resend" })}${button({ title: "Back to sign in", look: "quiet", wide: true, to: "sign-in" })}` });
const confirmedDoor = () => gate({ title: "Your email is confirmed", text: "You can sign in now.", body: button({ title: "Go to sign in", look: "main", wide: true, do: "confirmed" }) });
const oldLinkDoor = () => gate({ title: "This link has ended", text: "It was used, or its time is over. Nothing changed.", body: button({ title: "Send a new link", look: "main", wide: true, do: "resend" }) + button({ title: "Back to sign in", look: "quiet", wide: true, to: "sign-in" }) });
const newPassDoor = (_, d) => gate({ title: "Choose a new password", text: "You are signed out on all your devices, and we confirm it by email.", body: kit.form({ id: "fresh", fields: [newPass], after: () => button({ title: "Save the password", look: "main", wide: true, form: "fresh" }), save: (v) => { d.me.pass = v.pass; d.mail = d.me.email; d.doors.person = { wrong: 0, until: 0 }; delete kit.ui.forms["in-person"]; kit.toast("Your new password is saved. Sign in with it"); kit.go("sign-in"); } }) });

/* ---------- a reminder that rings while the app is open ---------- */
const bell = { on: 0, sound: null,
  stop() { clearInterval(bell.on); bell.on = 0; bell.sound?.close?.(); bell.sound = null; },
  start() {
    if (bell.on) return;
    try { bell.sound = new (window.AudioContext || window.webkitAudioContext)(); } catch { bell.sound = null; }
    const ring = () => {
      if (kit.ui.over?.name !== "ring") { bell.stop(); return; }
      const s = bell.sound;
      if (!s || s.state !== "running") { s?.resume?.()?.catch?.(() => {}); return; }
      [0, 0.24].forEach((wait) => { const o = s.createOscillator(), g = s.createGain(), at = s.currentTime + wait; o.frequency.value = 880; g.gain.setValueAtTime(0.16, at); g.gain.exponentialRampToValueAtTime(0.001, at + 0.2); o.connect(g).connect(s.destination); o.start(at); o.stop(at + 0.21); });
    };
    bell.on = setInterval(ring, 1300); setTimeout(ring, 80);
  } };
