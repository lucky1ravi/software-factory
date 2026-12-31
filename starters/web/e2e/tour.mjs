/**
 * Photographs the sign-in page, every screen in the menu and the pages that they lead to, on a
 * computer and on a phone, into SCREENS_DIR.
 * Then it goes through the walks in walks.mjs, as a person would, and makes the app fail
 * on purpose (failures.mjs).
 * The screen test on the backend (ScreenTour) starts the app and runs this.
 */
import { createHmac } from "node:crypto";
import { writeFileSync } from "node:fs";
import { chromium } from "@playwright/test";
import { failOnPurpose } from "./failures.mjs";
import { furtherPages, settled } from "./pages.mjs";
import { addRecords, moreScreens } from "./tour-data.mjs";

const { BASE_URL, E2E_EMAIL, E2E_PASSWORD, SCREENS_DIR, CHROMIUM_PATH } = process.env;
const SIZES = { desktop: { width: 1280, height: 800 }, phone: { width: 360, height: 740 } };
// The second one is the menu of products that were made before it moved to the side.
const MENU = 'nav[aria-label="Main menu"], header nav';
const TALLEST = 4000;
const MOST_SCREENS = 30;
const MOST_WALKS = 40;
// The most one walk may take, so that a stuck one doesn't use up the tour's time.
const WALK_SECONDS = 30;
const ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
// It stands there from the start, and goes at the end. So nobody takes half a tour for a whole one.
const UNFINISHED = "The tour of the screens (e2e/tour.mjs) ended early, so nobody has looked at the rest.";

/** The code an authenticator app would show for this key now (RFC 6238). */
function code(key) {
  let bits = "";
  for (const sign of key) bits += ALPHABET.indexOf(sign).toString(2).padStart(5, "0");
  const bytes = Buffer.from(bits.match(/.{8}/g).map((eight) => parseInt(eight, 2)));
  const step = Buffer.alloc(8);
  step.writeBigUInt64BE(BigInt(Math.floor(Date.now() / 30_000)));
  const hash = createHmac("sha1", bytes).update(step).digest();
  const start = hash[hash.length - 1] & 0x0f;
  return String((hash.readUInt32BE(start) & 0x7fffffff) % 1_000_000).padStart(6, "0");
}

async function signIn(page) {
  await page.goto(BASE_URL);
  await page.getByLabel("Email").fill(E2E_EMAIL);
  await page.getByLabel("Password").fill(E2E_PASSWORD);
  await page.getByRole("button", { name: "Continue" }).click();
  // The first time only: perhaps a new password, then a second factor and codes to keep.
  const key = page.getByText("Or type this key");
  const change = page.getByLabel("New password");
  await key.or(change).first().waitFor();
  if (await change.isVisible()) {
    await change.fill(`${E2E_PASSWORD} and mine`);
    await page.getByRole("button", { name: "Save password" }).click();
  }
  const shown = await key.innerText();
  await page.getByLabel("Six-digit code").fill(code(shown.split(": ")[1].trim()));
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByRole("button", { name: "I have saved them" }).click();
  // Whoever has only one page has no menu, but always their own account.
  const account = page.getByRole("button", { name: /^Account of/ });
  await account.or(page.locator(MENU)).first().waitFor();
}

/** Calls the app's own API as the person who is signed in. */
function caller(page) {
  return (method, path, body) =>
    page.evaluate(
      async ([method, path, body]) => {
        const token = document.cookie.match(/XSRF-TOKEN=([^;]+)/)?.[1] ?? "";
        const answer = await fetch(path, {
          method,
          headers: { "Content-Type": "application/json", "X-XSRF-TOKEN": decodeURIComponent(token) },
          body: body === undefined ? undefined : JSON.stringify(body),
        });
        if (!answer.ok) throw new Error(`${method} ${path} answered ${answer.status}`);
        const text = await answer.text();
        return text ? JSON.parse(text) : null;
      },
      [method, path, body],
    );
}

const slug = (words) =>
  words.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40) || "screen";

/** A name for a page's pictures. Two pages may be called the same, or in letters that no file has. */
function fileName(words, taken) {
  let name = slug(words);
  for (let n = 2; taken.has(name); n += 1) name = `${slug(words).slice(0, 36)}-${n}`;
  taken.add(name);
  return name;
}

// Playwright colours its messages, and the person reads them as plain text.
const inOneLine = (error) =>
  String(error.message ?? error).replace(/\u001b\[[0-9;]*m/g, "").split("\n").slice(0, 3).join(" ").slice(0, 250);

/** Lines that stand in their file at once, so that they are told even if the tour ends early. */
function told(file) {
  const lines = new Set();
  const write = () => writeFileSync(`${SCREENS_DIR}/${file}`, [...lines].join("\n"));
  write();
  return {
    push: (...more) => {
      for (const line of more) lines.add(line);
      write();
    },
    drop: (line) => {
      lines.delete(line);
      write();
    },
  };
}

async function readWalks(problems) {
  try {
    const { walks = [] } = await import("./walks.mjs");
    return walks;
  } catch (error) {
    const missing = error.code === "ERR_MODULE_NOT_FOUND" && String(error.url ?? "").endsWith("/walks.mjs");
    if (!missing) problems.push(`e2e/walks.mjs can't be read: ${inOneLine(error)}`);
    return [];
  }
}

/** Goes through each walk as the signed-in person, and names the ones that worked. */
async function walkThrough(context, walks, problems) {
  const walked = told("walked.txt");
  for (const { name, run } of walks) {
    const page = await context.newPage();
    page.setDefaultTimeout(10_000);
    const errors = [];
    page.on("pageerror", (error) => errors.push(inOneLine(error)));
    let timer;
    try {
      const tooLong = new Promise((_, stop) => {
        timer = setTimeout(() => stop(new Error(`it took more than ${WALK_SECONDS} seconds`)), WALK_SECONDS * 1000);
      });
      await Promise.race([page.goto(BASE_URL).then(() => run(page, BASE_URL)), tooLong]);
      if (errors.length) problems.push(`The walk "${name}": the page stops with an error: ${errors[0]}`);
      else walked.push(name);
    } catch (error) {
      problems.push(`The walk "${name}" failed: ${inOneLine(error)}`);
    } finally {
      clearTimeout(timer);
      await page.close();
    }
  }
}

const browser = await chromium.launch(CHROMIUM_PATH ? { executablePath: CHROMIUM_PATH } : {});
const problems = told("problems.txt");
problems.push(UNFINISHED);
// For the person who approves: what there was no time for.
const notes = told("notes.txt");
try {
  const context = await browser.newContext({ viewport: SIZES.desktop, reducedMotion: "reduce" });
  const page = await context.newPage();
  page.setDefaultTimeout(15_000);
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error).slice(0, 200)));
  // The page people meet first, before anybody is signed in.
  await page.goto(BASE_URL);
  await page.getByLabel("Email").waitFor();
  for (const [size, viewport] of Object.entries(SIZES)) {
    await page.setViewportSize(viewport);
    await page.screenshot({ path: `${SCREENS_DIR}/sign-in-${size}.png`, fullPage: true });
  }
  await page.setViewportSize(SIZES.desktop);
  await signIn(page);
  try {
    await addRecords(caller(page));
  } catch (error) {
    problems.push(`e2e/tour-data.mjs stopped: ${String(error.message).split("\n")[0]}`);
  }
  const menu = await page
    .locator(MENU)
    .locator("a")
    // Below its name can be how many wait there, and that is different every time.
    .evaluateAll((links) => links.map((a) => [a.getAttribute("href"), a.innerText.trim().split("\n")[0]]));
  // Without a menu there is one page, and that's where the person is now.
  if (!menu.length) menu.push([new URL(page.url()).hash || "#/", await page.locator("h1").first().innerText()]);
  const screens = [...menu, ...moreScreens];
  const names = new Set(["sign-in"]);
  /** Takes the picture of one page at one size, and says what is wrong there. */
  const photograph = async (href, words, name, size) => {
    const viewport = SIZES[size];
    errors.length = 0;
    await page.setViewportSize(viewport);
    await page.goto(new URL(href, BASE_URL).href);
    await page.reload();
    await settled(page);
    for (const error of errors.slice(0, 3)) problems.push(`${words}: the page stops with an error: ${error}`);
    if (size === "desktop") screens.push(...(await furtherPages(page, words, screens)));
    // Where the menu stays, the page scrolls in a box of its own, and that box counts too.
    const [wider, tall] = await page.evaluate(() => {
      const all = document.documentElement;
      const box = document.querySelector(".k-scroll");
      return [
        Math.max(all.scrollWidth - innerWidth, box ? box.scrollWidth - box.clientWidth : 0),
        all.scrollHeight + (box ? box.scrollHeight - box.clientHeight : 0),
      ];
    });
    if (wider > 0) problems.push(`${words}: on a ${size} screen the page is ${wider} pixels too wide.`);
    await page.setViewportSize({ width: viewport.width, height: Math.min(Math.max(tall, viewport.height), TALLEST) });
    await page.screenshot({
      path: `${SCREENS_DIR}/${name}-${size}.png`,
      fullPage: true,
      clip: { x: 0, y: 0, width: viewport.width, height: Math.min(tall, TALLEST) },
    });
  };
  // The list grows on the way: a list of things leads to one thing, and that one to its parts.
  for (const [href, words] of screens) {
    if (names.size > MOST_SCREENS) break;
    const name = fileName(words, names);
    for (const size of Object.keys(SIZES)) {
      // One page that doesn't open is no reason to leave out the others.
      await photograph(href, words, name, size).catch((error) => {
        problems.push(`${words}: there is no picture of this page on a ${size} screen: ${inOneLine(error)}`);
      });
    }
  }
  const unseen = screens.slice(MOST_SCREENS).map(([, words]) => words);
  if (unseen.length) notes.push(`Nobody has looked at these pages, because there was only time for ${MOST_SCREENS}: ${unseen.join(", ")}.`);
  // After the pictures, so that what a walk adds is not in them. A walk may only work once
  // on the same records, so the ones where nothing is saved come first.
  const all = await readWalks(problems);
  // The newest are at the end, and they are what this change is about.
  const walks = all.slice(-MOST_WALKS);
  if (all.length > MOST_WALKS) notes.push(`There was only time for the last ${MOST_WALKS} of ${all.length} walks.`);
  const failed = await failOnPurpose(context, BASE_URL, screens.slice(0, MOST_SCREENS), walks);
  if (failed.left) notes.push(`The pages were made to fail ${failed.done} times. There was no time for ${failed.left} more.`);
  writeFileSync(`${SCREENS_DIR}/failed-on-purpose.txt`, [failed.tried, ...failed.problems].join("\n"));
  await walkThrough(context, walks, problems);
  problems.drop(UNFINISHED);
} catch (error) {
  problems.push(`It stopped here: ${inOneLine(error)}`);
  throw error;
} finally {
  await browser.close();
}
