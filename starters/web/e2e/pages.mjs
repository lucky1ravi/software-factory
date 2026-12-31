/**
 * Finds the pages that no menu leads to, such as the page of one thing (#/things/7) that a
 * list of things leads to, and the parts of that page. One page of each kind is enough.
 */
const MOST_ON_ONE_PAGE = 5;

/** An address without what differs from entry to entry: "#/things/7/notes" is "#/things/…/notes". */
const kindOf = (href) =>
  href.split("?")[0].split("/").map((part) => (/\d/.test(part) ? "…" : part)).join("/");

/** Waits until the page asks for nothing more, or five seconds: one with live news never gets there. */
export const settled = (page) =>
  page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => undefined);

const isBelow = (to, href) => href !== "#/" && to.startsWith(`${href.split("?")[0]}/`);

/**
 * The pages that the open one leads to and that aren't in `screens` yet. They are, as there,
 * [address, name]. `words` is the name of the open page.
 */
export async function furtherPages(page, words, screens) {
  const known = new Set(["#/", ...screens.map(([href]) => kindOf(href))]);
  const links = await page
    .locator('a[href^="#/"]')
    .evaluateAll((all) => all.filter((a) => a.checkVisibility()).map((a) => [a.getAttribute("href"), a.innerText]));
  const found = [];
  for (const [to, text] of links) {
    const kind = kindOf(to);
    if (known.has(kind) || found.length === MOST_ON_ONE_PAGE) continue;
    known.add(kind);
    // The nearest page above it, such as the list for one thing, and that thing for its notes.
    const above = screens.findLast(([href]) => isBelow(to, href))?.[1];
    const own = text.trim().split("\n")[0].replace(/\s*\d+$/, "");
    if (kind.endsWith("…") || !own) found.push([to, `${above ?? words}, one entry`]);
    else found.push([to, above ? `${above}, ${own}` : own]);
  }
  return found;
}
