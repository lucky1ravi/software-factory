/**
 * Makes the app fail on purpose, and looks at what a person is left with. The tour runs it.
 * First every screen opens while the calls for its data go wrong. Then every walk is walked
 * while the calls that change something go wrong.
 */
import { settled } from "./pages.mjs";

const HTML = { contentType: "text/html", body: "<html><h1>Bad Gateway</h1></html>" };
const NEVER = "never";
const LOST = "lost";
// The browser knows it before anything is sent, as without Wi-Fi. What asks the server may
// then wait for the connection without a word.
const OFFLINE = "offline";
const READING = [
  ["the connection is lost", LOST],
  ["the computer is offline", OFFLINE],
  ["the server has a fault", { status: 500, body: "" }],
  ["the server is being restarted", { status: 502, ...HTML }],
  ["a web page comes instead of data", { status: 200, ...HTML }],
  ["the sign-in has ended", { status: 401, body: "" }],
  ["the person may not see it", { status: 403, body: "" }],
  ["it isn't there any more", { status: 404, body: "" }],
  ["the answer takes very long", NEVER],
];
const CHANGING = READING.filter(([, how]) => how === LOST || how.status >= 500);
// Words that only a programmer understands.
const TECHNICAL =
  /\bundefined\b|\bNaN\b|\[object |\b(?:Type|Syntax|Reference|Network)Error\b|Failed to fetch|Load failed|Unexpected token|is not valid JSON|<html|\b(?:[Ee]rror|[Ss]tatus|[Cc]ode|HTTP)(?: code)?:? [45]\d\d\b|Bad Gateway|Internal Server Error/;
const TELLS =
  /\bagain\b|connection|offline|available|allowed|reached|sign in|permission|isn't there|no longer|not found|deleted|doesn't exist/i;
const WAITS = /^(?:Loading|Please wait)\b.*$/m;
// A screen asks again a few times by itself before it gives up.
const GIVES_UP_MS = 12_000;
const AT_ONCE = 4;
// An app where much is wrong takes longest. What is found by then is enough to go on with.
const ENOUGH_MS = 300_000;
const MOST_PROBLEMS = 8;
const MOST_CALLS = 6;

const seen = (page) =>
  page.evaluate(() => {
    const shown = (e) => e.checkVisibility() && e.innerText.trim();
    // What the page says beside its buttons: "Save" again after "Saving…" is no message.
    const said = [];
    const texts = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (texts.nextNode()) {
      const inside = texts.currentNode.parentElement;
      const words = texts.currentNode.data.trim();
      if (words && !inside.closest("button, script, style") && inside.checkVisibility()) said.push(words);
    }
    return {
      said,
      text: document.body.innerText,
      busy: [...document.querySelectorAll('[aria-busy="true"]')].some((e) => e.checkVisibility()),
      told: [...document.querySelectorAll('[role="alert"]')].some(shown),
      typed: [...document.querySelectorAll("input, textarea")]
        .filter((e) => !["checkbox", "radio", "file", "search", "hidden"].includes(e.type) && e.value)
        .map((e) => e.value),
      menu: [...document.querySelectorAll("nav")].some((e) => e.checkVisibility()),
      title: [...document.querySelectorAll("h1")].map(shown).find(Boolean) ?? "",
      asks: !!document.querySelector('[role="dialog"], [role="alertdialog"], dialog[open]'),
    };
  });

const lines = (text) => text.split("\n").map((line) => line.trim()).filter(Boolean);

async function breakIt(route, how) {
  // The other side may have gone already, when the page was closed.
  if (how === NEVER) return;
  await (typeof how === "string" ? route.abort() : route.fulfill(how)).catch(() => undefined);
}

/** Who is signed in must be known, or there is no screen to look at. */
const isAsked = (request) => {
  const { pathname } = new URL(request.url());
  return pathname.startsWith("/api/") && pathname !== "/api/me";
};
const changes = (request) => request.method() !== "GET";

/** What is wrong with any page, whatever failed. */
function wrong(now, before, errors) {
  if (errors.length) return `the page stops with an error: ${errors[0]}`;
  if (lines(now.text).join("").length < 20 && !now.told && !WAITS.test(now.text)) return "the page is empty";
  const technical = now.text.match(TECHNICAL)?.[0];
  if (technical && !before.text.includes(technical)) return `it shows the technical text "${technical}"`;
  return "";
}

/** Runs in the page. The event comes again and again, because nobody knows when the page begins to listen. */
function beOffline() {
  Object.defineProperty(navigator, "onLine", { get: () => false });
  setInterval(() => window.dispatchEvent(new Event("offline")), 50);
}

async function open(context, errors, how) {
  const page = await context.newPage();
  if (how === OFFLINE) await page.addInitScript(beOffline);
  page.setDefaultTimeout(8000);
  page.on("pageerror", (error) => errors.push(String(error.message).split("\n")[0].slice(0, 160)));
  return page;
}

/** One screen, whose data doesn't come as it should. */
async function reading(context, address, before, how, only) {
  const errors = [];
  const page = await open(context, errors, how);
  try {
    let hit = false;
    await page.route("**/*", (route) => {
      const request = route.request();
      if (!isAsked(request) || changes(request)) return route.fallback();
      if (only && new URL(request.url()).pathname !== only) return route.fallback();
      hit = true;
      return breakIt(route, how);
    });
    await page.goto(address);
    if (how === NEVER) {
      await page.waitForTimeout(1500);
      return hit ? wrong(await seen(page), before, errors) : "";
    }
    const end = Date.now() + GIVES_UP_MS;
    let now;
    let problem;
    do {
      await page.waitForTimeout(400);
      now = await seen(page);
      problem = wrong(now, before, errors) || (how.status !== 401 && lost(now, before, only)) || silent(now, before, only);
    } while (problem && !errors.length && Date.now() < end);
    return hit ? problem : "";
  } finally {
    await page.close();
  }
}

/** A call that fails must not take the rest of the page away. */
function lost(now, before, only) {
  if (before.menu && !now.menu) return "the whole page is gone, also its menu";
  // The name of one thing comes with its data, so it can only go together with them.
  const name = JSON.stringify(before.title).slice(1, -1);
  const brought = [...before.answers].some(([path, text]) => (!only || path === only) && text.includes(name));
  return before.title && !now.title && !brought ? "the whole page is gone, also its title" : "";
}

/** Numbers and times go on by themselves: "just now" is soon "1 minute ago". */
const PAST = /\b(?:just now|yesterday|(?:\d+|an?) (?:second|minute|hour|day)s? ago)\b/gi;
const steady = (text) => lines(text).map((line) => line.replace(PAST, "#").replace(/\d+/g, "#"));

/**
 * A screen that lost its content has to say why. When only one call failed, a small part may
 * be all that is missing, but one line, such as the number at the bell, may go without a word.
 */
function silent(now, before, only) {
  const left = new Set(steady(now.text));
  const all = steady(before.text);
  if (now.busy || (WAITS.test(now.text) && !WAITS.test(before.text))) return "it goes on loading for ever";
  const gone = all.filter((line) => !left.has(line)).length;
  if (only ? gone < 2 : gone < 3 && gone < all.length / 4) return "";
  if (now.told || (TELLS.test(now.text) && ![...left].every((line) => all.includes(line)))) return "";
  return "it doesn't say that something went wrong";
}

/** One walk, where nothing that is saved arrives. */
async function changing(context, base, run, how) {
  const errors = [];
  const page = await open(context, errors);
  try {
    let asked;
    await page.route("**/*", async (route) => {
      const request = route.request();
      if (!isAsked(request) || !changes(request)) return route.fallback();
      const now = await seen(page).catch(() => undefined);
      // What a page sends by itself, such as "seen", is not what the person asked for.
      if (now && (now.typed.length || now.asks)) asked ??= now;
      return breakIt(route, how);
    });
    let worked = false;
    await page.goto(base);
    await run(page, base).then(
      () => (worked = true),
      () => undefined,
    );
    if (!asked) return "";
    const now = await seen(page);
    const problem = wrong(now, asked, errors);
    if (problem) return problem;
    if (worked) return "it looks as if it had worked";
    if (now.busy) return "it goes on loading for ever";
    const kept = [...now.typed];
    for (const value of asked.typed) {
      const at = kept.indexOf(value);
      if (at < 0) return "what the person typed is lost";
      kept.splice(at, 1);
    }
    return now.said.some((words) => !asked.said.includes(words)) ? "" : "it doesn't say that something went wrong";
  } finally {
    await page.close();
  }
}

/**
 * Fails every screen and every walk on purpose. Gives back what is wrong, one line each, how
 * often it tried, and for how many it had no time.
 */
export async function failOnPurpose(context, base, screens, walks) {
  const jobs = [];
  const end = Date.now() + ENOUGH_MS;
  for (const [href, words] of screens) {
    const address = new URL(href, base).href;
    const page = await open(context, []);
    const calls = new Set();
    const answers = new Map();
    page.on("request", (request) => {
      if (isAsked(request) && !changes(request)) calls.add(new URL(request.url()).pathname);
    });
    page.on("response", async (response) => {
      const path = new URL(response.url()).pathname;
      if (calls.has(path)) answers.set(path, await response.text().catch(() => ""));
    });
    // A page that only changes its "#" isn't loaded again, so each one gets a page of its own.
    const opens = await page.goto(address).then(() => true, () => false);
    await settled(page);
    const before = opens && { ...(await seen(page)), answers };
    await page.close();
    // The tour says it when a page doesn't open at all.
    if (!before) continue;
    READING.forEach(([what, how], turn) => {
      jobs.push([`${words}, when ${what}`, () => reading(context, address, before, how), turn + 1]);
    });
    // One part that fails, while the rest of the page works.
    for (const only of calls.size > 1 ? [...calls].slice(0, MOST_CALLS) : []) {
      const gone = { status: 404, body: "" };
      jobs.push([`${words}, when only ${only} fails`, () => reading(context, address, before, gone, only), READING.length + 1]);
    }
  }
  for (const { name, run } of walks) {
    for (const [what, how] of CHANGING) {
      jobs.push([`"${name}", when ${what} while saving`, () => changing(context, base, run, how), 0]);
    }
  }
  // The walks first, and then one kind of failure after the other on all screens.
  jobs.sort((a, b) => a[2] - b[2]);
  const all = jobs.length;
  const found = [];
  const worker = async () => {
    for (let job = jobs.shift(); job && Date.now() < end; job = jobs.shift()) {
      const [what, look] = job;
      const problem = await look().catch((error) => `this couldn't be tried: ${String(error.message).split("\n")[0]}`);
      if (problem) found.push([problem, what]);
    }
  };
  await Promise.all(Array.from({ length: AT_ONCE }, worker));
  const done = all - jobs.length;
  const tried = `Failed on purpose ${done} of ${all} times.`;
  // The same fault on every screen is one fault, so the lines say it once.
  const together = new Map();
  for (const [problem, what] of found) together.set(problem, [...(together.get(problem) ?? []), what]);
  const problems = [...together]
    .slice(0, MOST_PROBLEMS)
    .map(([problem, where]) => {
      const more = where.length > 2 ? ` and ${where.length - 2} more` : "";
      return `${where.slice(0, 2).join("; ")}${more}: ${problem}.`;
    });
  return { problems, tried, done, left: jobs.length };
}
