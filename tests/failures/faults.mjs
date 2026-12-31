/**
 * Checks the program that makes a product fail on purpose (starters/web/e2e/failures.mjs).
 * It must find every fault that product.html can have, and nothing in the good version. The
 * pages that it's tried on are found by pages.mjs, which must find each kind once.
 *
 *   node tests/failures/faults.mjs [the name of a fault, if not all]
 */
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { failOnPurpose } from "../../starters/web/e2e/failures.mjs";
import { furtherPages } from "../../starters/web/e2e/pages.mjs";

const e2e = createRequire(new URL("../../starters/web/e2e/package.json", import.meta.url));
const { chromium } = e2e("@playwright/test");
const PAGE = readFileSync(new URL("product.html", import.meta.url));
const AT_ONCE = 4;

const LIST = [["#/things", "Things"]];
const ONE = [["#/things/7", "One thing"]];
const ADD = {
  name: "Add a thing",
  run: async (page, base) => {
    await page.goto(`${base}#/things`);
    await page.getByRole("button", { name: "Add a thing" }).click();
    await page.getByLabel("Name").fill("Blue lamp");
    await page.getByRole("button", { name: "Save" }).click();
    await page.getByText("Blue lamp is saved").waitFor();
  },
};
// A page with live news keeps a connection open, so it's never through with loading.
const LIVE = "live";
/** The fault, where it shows, and what the program has to say about it. */
const FAULTS = [
  ["technical", LIST, /technical text/],
  ["undefined", LIST, /technical text "undefined"/],
  ["forever", LIST, /goes on loading for ever/],
  ["silent", LIST, /doesn't say that something went wrong/],
  ["silent", ONE, /doesn't say that something went wrong/],
  ["white", LIST, /the page is empty/],
  ["whole-page", LIST, /the whole page is gone, also its menu/],
  ["title-gone", LIST, /the whole page is gone, also its title/],
  ["title-gone", ONE, /the whole page is gone, also its title/],
  ["crash", ADD, /stops with an error/],
  ["as-if-saved", ADD, /looks as if it had worked/],
  ["text-lost", ADD, /what the person typed is lost/],
  ["mute", ADD, /doesn't say that something went wrong/],
  ["stuck", ADD, /goes on loading for ever/],
];

// Every time the list is asked for, its times are a minute older, as in a real product.
let asked = 0;
const added = () => (asked++ ? `${asked - 1} minute${asked > 2 ? "s" : ""} ago` : "just now");
const DATA = {
  "GET /api/things": () => ["Red chair", "Green table", "Old clock", "Tall shelf"].map((name) => ({ name, added: added() })),
  "GET /api/things/7": () => ({ name: "Old clock" }),
  "GET /api/bell": () => ({ fresh: 3 }),
  "POST /api/things": () => ({}),
};
const server = createServer((request, answer) => {
  if (request.url === "/api/live") {
    answer.writeHead(200, { "Content-Type": "text/event-stream" });
    answer.write(": here\n\n");
    return;
  }
  const data = DATA[`${request.method} ${request.url}`];
  answer.writeHead(200, { "Content-Type": data ? "application/json" : "text/html" });
  answer.end(data ? JSON.stringify(data()) : PAGE);
});
await new Promise((ready) => server.listen(0, "127.0.0.1", ready));
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });

/** Gives back what is wrong with the check itself, or "". */
async function check(fault, where, says) {
  const context = await browser.newContext();
  try {
    const base = `http://127.0.0.1:${server.address().port}/${fault}/`;
    const [screens, walks] = where === ADD ? [[], [ADD]] : [where, []];
    const { problems, tried } = await failOnPurpose(context, base, screens, walks);
    const [, done, all] = tried.match(/(\d+) of (\d+)/);
    if (done !== all || all === "0") return `not everything was tried: ${tried}`;
    if (!says) return problems.length ? `a false alarm: ${problems.join(" ")}` : "";
    return problems.some((one) => says.test(one)) ? "" : `not found. It said: ${problems.join(" ") || "nothing"}`;
  } finally {
    await context.close();
  }
}

/** The menu leads only to the list, the list to one thing, and that one to its notes. */
async function findsPages() {
  const page = await browser.newPage();
  try {
    const screens = [...LIST];
    for (const [href, words] of screens) {
      await page.goto(`http://127.0.0.1:${server.address().port}/good/${href}`);
      await page.reload({ waitUntil: "networkidle" });
      screens.push(...(await furtherPages(page, words, screens)));
    }
    const right = "#/things Things, #/things/7 Things, one entry, #/help Help, #/things/7/notes Things, one entry, Notes";
    const found = screens.map((one) => one.join(" ")).join(", ");
    return found === right ? "" : `found: ${found}`;
  } finally {
    await page.close();
  }
}

const only = process.argv.slice(2);
const all = [["good", LIST], ["good", ONE], ["good", ADD], ["plain", LIST], ["plain", ONE], [LIVE, LIST], ...FAULTS];
const jobs = all.filter(([fault]) => !only.length || only.includes(fault));
const faults = jobs.filter(([, , says]) => says).length;
let wrong = 0;
const worker = async () => {
  for (let job = jobs.shift(); job; job = jobs.shift()) {
    const problem = await check(...job);
    if (problem) wrong += 1;
    const place = job[1] === ADD ? "the form" : job[1] === ONE ? "one thing" : "the list";
    console.log(`${problem ? "WRONG" : "right"}  ${job[0]}, ${place}${problem ? `: ${problem}` : ""}`);
  }
};
await Promise.all(Array.from({ length: AT_ONCE }, worker));
const missed = await findsPages();
if (missed) wrong += 1;
console.log(`${missed ? "WRONG" : "right"}  the pages that no menu leads to${missed ? `: ${missed}` : ""}`);
await browser.close();
server.closeAllConnections();
server.close();
console.log(wrong ? `${wrong} are wrong.` : `All ${faults} faults found, and no false alarm.`);
process.exitCode = wrong ? 1 : 0;
